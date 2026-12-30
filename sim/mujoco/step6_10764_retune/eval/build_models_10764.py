"""Build uniformly scaled 107.64 kg copies of the 13 Unit-1 walking models in /workspace/unit1_step6/models_10764/.
Leaves /workspace/handoff/u1_review_1217 completely untouched (read-only).
Basis: FS-L-male = 107.640000 kg (matches Step 5 kick models and Rev C fab package).
Fixes the meta.json link_mm bug (link_mm is a float, not a dict) by measuring exact physical thigh/shank link length
directly from each variant's compiled MuJoCo XML!
All numbers are MuJoCo simulation ESTIMATES."""
import os, sys, json, copy, hashlib
import xml.etree.ElementTree as ET
import numpy as np
import mujoco

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'sim', 'mujoco'))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))
import fullsize_parametric as FP
import roadmap_step6_knee_walk as ST6

OUT_ROOT = os.path.abspath(os.path.join(HERE, '..', 'models'))
REF_XML = os.path.join(REPO, 'sim', 'mujoco', 'models', 'six_foot_L_scenarioC', 'clrfull_L', 'unit1_L.xml')
REF_META = os.path.join(REPO, 'sim', 'mujoco', 'models', 'six_foot_L_scenarioC', 'clrfull_L', 'unit1_L.meta.json')

def scale_xml_str(xml_str, k):
    root = ET.fromstring(xml_str)
    n_scaled = 0
    for el in root.iter('inertial'):
        if 'mass' in el.attrib:
            el.attrib['mass'] = f"{float(el.attrib['mass']) * k:.10g}"
            n_scaled += 1
        if 'diaginertia' in el.attrib:
            vals = [float(x) * k for x in el.attrib['diaginertia'].split()]
            el.attrib['diaginertia'] = ' '.join(f"{v:.10g}" for v in vals)
        if 'fullinertia' in el.attrib:
            vals = [float(x) * k for x in el.attrib['fullinertia'].split()]
            el.attrib['fullinertia'] = ' '.join(f"{v:.10g}" for v in vals)
    return ET.tostring(root, encoding='unicode'), n_scaled

def measure_link_mm(m):
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    j_hp = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, 'L_hip_pitch')
    j_kn = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, 'L_knee')
    j_ap = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, 'L_ankle_pitch')
    l_thigh = float(np.linalg.norm(d.xanchor[j_kn] - d.xanchor[j_hp])) * 1000.0
    l_shank = float(np.linalg.norm(d.xanchor[j_ap] - d.xanchor[j_kn])) * 1000.0
    return 0.5 * (l_thigh + l_shank), l_thigh, l_shank

def main():
    os.makedirs(OUT_ROOT, exist_ok=True)
    ref_xml_str = open(REF_XML).read()
    ref_meta = json.load(open(REF_META))
    m_ref = mujoco.MjModel.from_xml_path(REF_XML)
    ref_mass_orig = float(m_ref.body_mass.sum())
    ref_link_meas, _, _ = measure_link_mm(m_ref)
    print(f"Ref link_mm in meta={ref_meta['link_mm']:.3f} mm, measured={ref_link_meas:.3f} mm")

    fslm_xml, _ = FP.build_xml(1830.0, 'standard', 'male', self_collide=False)
    fslm_mass_orig = float(mujoco.MjModel.from_xml_string(fslm_xml).body_mass.sum())
    k_mass = 107.64 / fslm_mass_orig
    print(f"Basis FS-L-male orig={fslm_mass_orig:.6f} kg -> target=107.640000 kg, k={k_mass:.10f}")

    manifest = dict(basis='FS-L-male', target_kg=107.64, orig_fslm_kg=fslm_mass_orig, k_mass=k_mass, models={})
    for name, h_mm, tier, sex in ST6.TARGETS_13:
        vroot = os.path.join(OUT_ROOT, name)
        vdir = os.path.join(vroot, 'clrfull_L')
        os.makedirs(vdir, exist_ok=True)
        xml_path = os.path.join(vdir, 'unit1_L.xml')
        meta_path = os.path.join(vdir, 'unit1_L.meta.json')

        if tier == 'ref':
            src_xml = ref_xml_str
        else:
            src_xml, _ = FP.build_xml(h_mm, tier, sex, self_collide=False)
        m_orig = mujoco.MjModel.from_xml_string(src_xml)
        orig_kg = float(m_orig.body_mass.sum())

        scaled_xml, n_sc = scale_xml_str(src_xml, k_mass)
        with open(xml_path, 'w') as f:
            f.write(scaled_xml)
        m_new = mujoco.MjModel.from_xml_path(xml_path)
        new_kg = float(m_new.body_mass.sum())
        link_mm_meas, l_th, l_sh = measure_link_mm(m_new)

        s_ratio = h_mm / 1830.0
        mass_ratio_vs_orig_ref = new_kg / ref_mass_orig
        meta = copy.deepcopy(ref_meta)
        meta['H_mm'] = h_mm
        meta['s'] = ref_meta['s'] * s_ratio
        meta['total_mass_kg_input'] = new_kg
        if isinstance(meta.get('body_mass_kg'), dict):
            meta['body_mass_kg'] = {bk: bv * mass_ratio_vs_orig_ref for bk, bv in meta['body_mass_kg'].items()}
        for fk in ('hip_width_mm', 'shoulder_width_mm', 'torso_height_mm', 'ankle_height_mm', 'foot_length_mm', 'foot_width_mm'):
            if fk in meta and isinstance(meta[fk], (int, float)):
                meta[fk] = meta[fk] * s_ratio
        # FIX: link_mm is a float! Scale it using the exact measured physical link length from the variant XML!
        meta['link_mm'] = ref_meta['link_mm'] * (link_mm_meas / ref_link_meas)
        gs = mass_ratio_vs_orig_ref * s_ratio
        for a in meta['actuators']:
            a['kp'] = a['kp'] * gs
            a['kv'] = a['kv'] * gs * (s_ratio ** 0.5)
        with open(meta_path, 'w') as f:
            json.dump(meta, f)

        k_val = h_mm / 584.0
        rho = mass_ratio_vs_orig_ref / (s_ratio ** 3)
        md5 = hashlib.md5(scaled_xml.encode()).hexdigest()
        manifest['models'][name] = dict(
            name=name, root=os.path.relpath(vroot, REPO), xml=os.path.relpath(xml_path, REPO), h_mm=h_mm, tier=tier, sex=sex,
            orig_mass_kg=round(orig_kg, 6), mass_kg=round(new_kg, 6),
            link_mm=round(meta['link_mm'], 3),
            k_val=k_val, rho=rho, mass_ratio=mass_ratio_vs_orig_ref,
            skin_mm=5.0 if tier == 'hd' else 2.0, n_inertials_scaled=n_sc, md5=md5
        )
        print(f"  {name:16s}: {new_kg:7.3f} kg  link_mm={meta['link_mm']:7.2f} (th={l_th:.1f}, sh={l_sh:.1f})")

    with open(os.path.join(OUT_ROOT, 'manifest_10764.json'), 'w') as f:
        json.dump(manifest, f, indent=2)

if __name__ == '__main__':
    main()
