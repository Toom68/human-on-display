"""Procedural Cycles PBR materials for HUMAN ON DISPLAY v2 (W18b / R2 Art Direction).

Implements docs/ART_DIRECTION.md & docs/REAL_MATERIALS.md:
- Continuous matte-black shadow-box frame & dark industrial chassis backing
- Gunmetal gears with oil-grimed AO recesses + polished edge wear bands + dry bolt rust
- Hammered/heat-blued bent mild steel ribs & weathered patinated sheet-metal plates (CP-1..3)
- Matte-powdered silicone organ crests + wet-gloss recessed crevices + fatty adipose SSS
- Translucent amber-yellow serous seepage at flesh-metal junctions
- Restrained dark oxblood blood (mostly matte dried, selective wet gloss at 2-3 focal zones)
- Frosted laboratory sight-glass supply main (deep oxblood, no neon glow) & dark smoked return main
- Realistic 24mm acrylic doll-eye iris shading (radial stroma, collarette, limbal ring, corneal bulge)
"""

import bpy


def _new_mat(name: str):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (800, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (420, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _set_input(node, names, value):
    if isinstance(names, str):
        names = [names]
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return node.inputs[n]
    return None


def build_all_materials() -> dict[str, bpy.types.Material]:
    mats = {}

    # 1. Dark oiled industrial chassis backing board (replaces 1970s wood-slat panelling)
    m = _new_mat("IndustrialChassisBoard")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    grime_n = nt.nodes.new("ShaderNodeTexNoise")
    grime_n.inputs["Scale"].default_value = 6.5
    grime_n.inputs["Detail"].default_value = 12.0
    grime_n.inputs["Roughness"].default_value = 0.72
    grime_n.inputs["Distortion"].default_value = 0.6
    nt.links.new(geom.outputs["Position"], grime_n.inputs["Vector"])

    fine_n = nt.nodes.new("ShaderNodeTexNoise")
    fine_n.inputs["Scale"].default_value = 65.0
    fine_n.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], fine_n.inputs["Vector"])

    ramp_bg = nt.nodes.new("ShaderNodeValToRGB")
    ramp_bg.color_ramp.elements[0].position = 0.25
    ramp_bg.color_ramp.elements[0].color = (0.005, 0.0055, 0.0065, 1.0)
    ramp_bg.color_ramp.elements[1].position = 0.80
    ramp_bg.color_ramp.elements[1].color = (0.017, 0.018, 0.020, 1.0)
    nt.links.new(grime_n.outputs["Fac"], ramp_bg.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = 0.055
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.90
    nt.links.new(ramp_bg.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    _set_input(bsdf, "Metallic", 0.12)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.42  # oily dark patches
    mr.inputs["To Max"].default_value = 0.86  # matte charcoal dust
    nt.links.new(grime_n.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.001
    nt.links.new(fine_n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["wood_board"] = m

    # 2. Continuous matte-black shadow-box frame perimeter (no wood foil, no extension seams)
    m = _new_mat("MatteBlackShadowBoxFrame")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 140.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.008, 0.0085, 0.010, 1.0))
    _set_input(bsdf, "Metallic", 0.18)
    _set_input(bsdf, "Roughness", 0.56)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.0003
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["frame_matte_black"] = m

    # 3. Matte-black PETG housings / buried mounts / structural brackets
    m = _new_mat("MatteBlackPETG")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 110.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.012, 0.012, 0.015, 1.0))
    _set_input(bsdf, "Roughness", 0.62)
    _set_input(bsdf, "Metallic", 0.05)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["matte_black"] = m

    # 4. Dark charcoal gallery plaster wall & dark floor
    m = _new_mat("GalleryWall")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.78
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (0.006, 0.0065, 0.008, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.015, 0.0155, 0.018, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    _set_input(bsdf, "Roughness", 0.92)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.0025
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["gallery_wall"] = m

    # Helper for gunmetal / weathered industrial metals with:
    # - oil-grimed AO recesses
    # - polished metallic edge wear bands (Pointiness)
    # - dry rust scale patches
    def make_industrial_metal(
        name,
        base_lo,
        base_hi,
        wear_col,
        rust_col,
        rust_amt,
        rough_lo,
        rough_hi,
        metallic=0.90,
        noise_scale=42.0,
        bump_str=0.22,
        wear_strength=0.45,
        oil_ao_dist=0.016,
    ):
        m = _new_mat(name)
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        geom = nt.nodes.new("ShaderNodeNewGeometry")

        n1 = nt.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = noise_scale
        n1.inputs["Detail"].default_value = 12.0
        n1.inputs["Roughness"].default_value = 0.72
        nt.links.new(geom.outputs["Position"], n1.inputs["Vector"])

        n_rust = nt.nodes.new("ShaderNodeTexNoise")
        n_rust.inputs["Scale"].default_value = noise_scale * 0.48
        n_rust.inputs["Detail"].default_value = 10.0
        n_rust.inputs["Roughness"].default_value = 0.70
        n_rust.inputs["Distortion"].default_value = 0.9
        nt.links.new(geom.outputs["Position"], n_rust.inputs["Vector"])

        ramp_m = nt.nodes.new("ShaderNodeValToRGB")
        ramp_m.color_ramp.elements[0].position = 0.28
        ramp_m.color_ramp.elements[0].color = (*base_lo, 1.0)
        ramp_m.color_ramp.elements[1].position = 0.76
        ramp_m.color_ramp.elements[1].color = (*base_hi, 1.0)
        nt.links.new(n1.outputs["Fac"], ramp_m.inputs["Fac"])

        # Polished wear bands on raised edges & tooth crests via Pointiness
        ramp_wear = nt.nodes.new("ShaderNodeValToRGB")
        ramp_wear.color_ramp.elements[0].position = 0.515
        ramp_wear.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        ramp_wear.color_ramp.elements[1].position = 0.585
        ramp_wear.color_ramp.elements[1].color = (wear_strength, wear_strength, wear_strength, 1.0)
        nt.links.new(geom.outputs["Pointiness"], ramp_wear.inputs["Fac"])

        mix_wear = nt.nodes.new("ShaderNodeMix")
        mix_wear.data_type = "RGBA"
        mix_wear.inputs["B"].default_value = (*wear_col, 1.0)
        nt.links.new(ramp_wear.outputs["Color"], mix_wear.inputs["Factor"])
        nt.links.new(ramp_m.outputs["Color"], mix_wear.inputs["A"])

        # Dry rust scale patches
        ramp_r = nt.nodes.new("ShaderNodeValToRGB")
        ramp_r.color_ramp.elements[0].position = max(0.08, 0.86 - rust_amt * 0.68)
        ramp_r.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        ramp_r.color_ramp.elements[1].position = min(0.96, 0.96 - rust_amt * 0.42)
        ramp_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(n_rust.outputs["Fac"], ramp_r.inputs["Fac"])

        mix_rust = nt.nodes.new("ShaderNodeMix")
        mix_rust.data_type = "RGBA"
        mix_rust.inputs["B"].default_value = (*rust_col, 1.0)
        nt.links.new(ramp_r.outputs["Color"], mix_rust.inputs["Factor"])
        nt.links.new(mix_wear.outputs["Result"], mix_rust.inputs["A"])

        # Oil-grimed recesses via AO
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 10
        ao.inputs["Distance"].default_value = oil_ao_dist
        ramp_ao = nt.nodes.new("ShaderNodeValToRGB")
        ramp_ao.color_ramp.elements[0].position = 0.25
        ramp_ao.color_ramp.elements[0].color = (0.08, 0.07, 0.06, 1.0)  # oil-black grime in recesses
        ramp_ao.color_ramp.elements[1].position = 0.92
        ramp_ao.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])

        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.88
        nt.links.new(mix_rust.outputs["Result"], mix_ao.inputs["A"])
        nt.links.new(ramp_ao.outputs["Color"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

        # Roughness: polished on wear bands, rougher on rust, slick-oily in recesses
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough_lo
        mr.inputs["To Max"].default_value = rough_hi
        nt.links.new(n_rust.outputs["Fac"], mr.inputs["Value"])

        mix_rough = nt.nodes.new("ShaderNodeMix")
        mix_rough.data_type = "FLOAT"
        mix_rough.inputs["B"].default_value = max(0.14, rough_lo * 0.72)
        nt.links.new(ramp_wear.outputs["Color"], mix_rough.inputs["Factor"])
        nt.links.new(mr.outputs["Result"], mix_rough.inputs["A"])
        nt.links.new(mix_rough.outputs["Result"], bsdf.inputs["Roughness"])

        mm = nt.nodes.new("ShaderNodeMapRange")
        mm.inputs["To Min"].default_value = metallic
        mm.inputs["To Max"].default_value = 0.12
        nt.links.new(ramp_r.outputs["Color"], mm.inputs["Value"])
        nt.links.new(mm.outputs["Result"], bsdf.inputs["Metallic"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.0006
        nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    # Gunmetal gears with oil-grimed recesses + polished wear bands (minimal brass — NOT steampunk!)
    mats["gear_deep"] = make_industrial_metal(
        "GearDeepGunmetal",
        (0.022, 0.024, 0.028), (0.062, 0.066, 0.074),
        wear_col=(0.18, 0.19, 0.21), rust_col=(0.11, 0.032, 0.011),
        rust_amt=0.36, rough_lo=0.34, rough_hi=0.72, metallic=0.88,
        noise_scale=48.0, bump_str=0.22, wear_strength=0.45,
    )
    mats["gear_mid"] = make_industrial_metal(
        "GearMidGunmetal",
        (0.042, 0.045, 0.052), (0.115, 0.120, 0.130),
        wear_col=(0.30, 0.31, 0.33), rust_col=(0.14, 0.040, 0.013),
        rust_amt=0.38, rough_lo=0.26, rough_hi=0.66, metallic=0.91,
        noise_scale=44.0, bump_str=0.24, wear_strength=0.58,
    )
    mats["gear_front"] = make_industrial_metal(
        "GearFrontBurnishedGunmetal",
        (0.065, 0.070, 0.078), (0.165, 0.172, 0.185),
        wear_col=(0.40, 0.42, 0.44), rust_col=(0.13, 0.038, 0.012),
        rust_amt=0.28, rough_lo=0.20, rough_hi=0.54, metallic=0.93,
        noise_scale=52.0, bump_str=0.20, wear_strength=0.68,
    )
    # Restrained dark oil-tarnished bronze/brass (only for barbs & escapement accents)
    mats["gear_brass"] = make_industrial_metal(
        "AgedDarkBrass",
        (0.095, 0.068, 0.028), (0.24, 0.175, 0.072),
        wear_col=(0.42, 0.32, 0.14), rust_col=(0.05, 0.048, 0.025),
        rust_amt=0.35, rough_lo=0.28, rough_hi=0.62, metallic=0.90,
        noise_scale=48.0, bump_str=0.20, wear_strength=0.50,
    )

    # Real bent mild-steel ribs: hammered (Voronoi peen dimples) & heat-blued!
    m_rib = _new_mat("RibHammeredBluedSteel")
    nt = m_rib.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    vor_peen = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_peen.feature = "F1"
    vor_peen.inputs["Scale"].default_value = 95.0
    nt.links.new(geom.outputs["Position"], vor_peen.inputs["Vector"])

    n_blue = nt.nodes.new("ShaderNodeTexNoise")
    n_blue.inputs["Scale"].default_value = 28.0
    n_blue.inputs["Detail"].default_value = 10.0
    n_blue.inputs["Distortion"].default_value = 1.1
    nt.links.new(geom.outputs["Position"], n_blue.inputs["Vector"])

    ramp_blue = nt.nodes.new("ShaderNodeValToRGB")
    ramp_blue.color_ramp.elements[0].position = 0.22
    ramp_blue.color_ramp.elements[0].color = (0.028, 0.036, 0.055, 1.0)  # deep heat-blued steel
    e_mid = ramp_blue.color_ramp.elements.new(0.56)
    e_mid.color = (0.095, 0.105, 0.125, 1.0)                             # dark forged steel
    ramp_blue.color_ramp.elements[2].position = 0.84
    ramp_blue.color_ramp.elements[2].color = (0.22, 0.23, 0.25, 1.0)     # peened highlight
    nt.links.new(n_blue.outputs["Fac"], ramp_blue.inputs["Fac"])

    # Slight H2O2 rust mottling on hammered steel
    ramp_rr = nt.nodes.new("ShaderNodeValToRGB")
    ramp_rr.color_ramp.elements[0].position = 0.68
    ramp_rr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_rr.color_ramp.elements[1].position = 0.86
    ramp_rr.color_ramp.elements[1].color = (0.65, 0.65, 0.65, 1.0)
    nt.links.new(n_blue.outputs["Fac"], ramp_rr.inputs["Fac"])

    mix_rr = nt.nodes.new("ShaderNodeMix")
    mix_rr.data_type = "RGBA"
    mix_rr.inputs["B"].default_value = (0.14, 0.038, 0.012, 1.0)
    nt.links.new(ramp_rr.outputs["Color"], mix_rr.inputs["Factor"])
    nt.links.new(ramp_blue.outputs["Color"], mix_rr.inputs["A"])
    nt.links.new(mix_rr.outputs["Result"], bsdf.inputs["Base Color"])

    _set_input(bsdf, "Metallic", 0.94)
    mr_rib = nt.nodes.new("ShaderNodeMapRange")
    mr_rib.inputs["To Min"].default_value = 0.20
    mr_rib.inputs["To Max"].default_value = 0.46
    nt.links.new(n_blue.outputs["Fac"], mr_rib.inputs["Value"])
    nt.links.new(mr_rib.outputs["Result"], bsdf.inputs["Roughness"])

    bump_rib = nt.nodes.new("ShaderNodeBump")
    bump_rib.inputs["Strength"].default_value = 0.32
    bump_rib.inputs["Distance"].default_value = 0.0009
    nt.links.new(vor_peen.outputs["Distance"], bump_rib.inputs["Height"])
    nt.links.new(bump_rib.outputs["Normal"], bsdf.inputs["Normal"])
    mats["rib_steel"] = m_rib

    # Real weathered sheet-metal cover plates (CP-1, CP-2, CP-3) — dark patinated cold-rolled steel
    mats["sheet_metal_plate"] = make_industrial_metal(
        "SheetMetalCoverPlate",
        (0.014, 0.015, 0.018), (0.056, 0.056, 0.058),
        wear_col=(0.24, 0.25, 0.27), rust_col=(0.14, 0.040, 0.012),
        rust_amt=0.46, rough_lo=0.28, rough_hi=0.68, metallic=0.91,
        noise_scale=28.0, bump_str=0.26, wear_strength=0.55, oil_ao_dist=0.025,
    )

    mats["dark_plate"] = make_industrial_metal(
        "DarkSubPlate",
        (0.016, 0.018, 0.021), (0.044, 0.048, 0.054),
        wear_col=(0.12, 0.13, 0.14), rust_col=(0.09, 0.028, 0.010),
        rust_amt=0.32, rough_lo=0.44, rough_hi=0.78, metallic=0.84,
        noise_scale=36.0, bump_str=0.20, wear_strength=0.30,
    )

    # Real 12.9-grade blackened M3/M4 socket-head cap screws (RM-5)
    mats["blackened_bolt"] = make_industrial_metal(
        "BlackenedSocketBolt",
        (0.015, 0.016, 0.019), (0.048, 0.052, 0.058),
        wear_col=(0.20, 0.21, 0.23), rust_col=(0.14, 0.042, 0.012),
        rust_amt=0.25, rough_lo=0.22, rough_hi=0.44, metallic=0.93,
        noise_scale=85.0, bump_str=0.12, wear_strength=0.55,
    )

    # Dry rust scale rings around bolts & seams
    mats["rust_scale"] = make_industrial_metal(
        "DryRustScale",
        (0.11, 0.030, 0.009), (0.20, 0.058, 0.016),
        wear_col=(0.15, 0.045, 0.014), rust_col=(0.08, 0.022, 0.006),
        rust_amt=0.88, rough_lo=0.72, rough_hi=0.92, metallic=0.14,
        noise_scale=95.0, bump_str=0.38, wear_strength=0.1,
    )

    # Real stainless jubilee clips (RM-4) & brushed stainless hardware
    mats["silver_hardware"] = make_industrial_metal(
        "StainlessHardware",
        (0.32, 0.34, 0.36), (0.58, 0.60, 0.62),
        wear_col=(0.74, 0.76, 0.78), rust_col=(0.16, 0.06, 0.025),
        rust_amt=0.14, rough_lo=0.18, rough_hi=0.38, metallic=0.96,
        noise_scale=70.0, bump_str=0.12, wear_strength=0.50,
    )

    # Real dark oiled steel chain (RM-3)
    mats["steel_chain"] = make_industrial_metal(
        "RealSteelChain",
        (0.012, 0.013, 0.016), (0.048, 0.050, 0.055),
        wear_col=(0.22, 0.23, 0.25), rust_col=(0.14, 0.042, 0.014),
        rust_amt=0.34, rough_lo=0.22, rough_hi=0.52, metallic=0.93,
        noise_scale=68.0, bump_str=0.18, wear_strength=0.55,
    )

    mats["rusted_staple"] = make_industrial_metal(
        "RustedSteelStaple",
        (0.10, 0.028, 0.008), (0.22, 0.062, 0.018),
        wear_col=(0.24, 0.10, 0.04), rust_col=(0.16, 0.032, 0.008),
        rust_amt=0.86, rough_lo=0.58, rough_hi=0.88, metallic=0.35,
        noise_scale=95.0, bump_str=0.32, wear_strength=0.25,
    )

    # Oil-dulled painted cast-iron red valve wheel
    mats["valve_red"] = make_industrial_metal(
        "ValveRedWeathered",
        (0.14, 0.014, 0.012), (0.28, 0.026, 0.020),
        wear_col=(0.22, 0.20, 0.19), rust_col=(0.08, 0.022, 0.010),
        rust_amt=0.48, rough_lo=0.36, rough_hi=0.72, metallic=0.28,
        noise_scale=55.0, bump_str=0.24, wear_strength=0.42,
    )

    # 5. Silicone Organ & Flesh Materials:
    # Anti-dust rule (ART_DIRECTION.md): matte-powdered exposed crests, wet-gloss in recessed crevices!
    def make_organ(
        name,
        col_lo,
        col_mid,
        col_hi,
        sss_weight=0.58,
        sss_scale=0.015,
        sss_radius=(1.0, 0.25, 0.16),
        rough_crest=0.58,
        rough_crevice=0.18,
        coat_crest=0.10,
        coat_crevice=0.92,
        bump_str=0.30,
        scale=38.0,
    ):
        m = _new_mat(name)
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        geom = nt.nodes.new("ShaderNodeNewGeometry")

        n1 = nt.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = scale
        n1.inputs["Detail"].default_value = 11.0
        n1.inputs["Roughness"].default_value = 0.68
        n1.inputs["Distortion"].default_value = 1.3
        nt.links.new(geom.outputs["Position"], n1.inputs["Vector"])

        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = scale * 1.25
        nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])

        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.24
        ramp.color_ramp.elements[0].color = (*col_lo, 1.0)
        e_mid = ramp.color_ramp.elements.new(0.55)
        e_mid.color = (*col_mid, 1.0)
        ramp.color_ramp.elements[2].position = 0.84
        ramp.color_ramp.elements[2].color = (*col_hi, 1.0)
        nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])

        # Capillary/fascia network from Voronoi edges
        ramp_v = nt.nodes.new("ShaderNodeValToRGB")
        ramp_v.color_ramp.elements[0].position = 0.0
        ramp_v.color_ramp.elements[0].color = (0.34, 0.11, 0.10, 1.0)
        ramp_v.color_ramp.elements[1].position = 0.14
        ramp_v.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(vor.outputs["Distance"], ramp_v.inputs["Fac"])

        mix_v = nt.nodes.new("ShaderNodeMix")
        mix_v.data_type = "RGBA"
        mix_v.blend_type = "MULTIPLY"
        mix_v.inputs["Factor"].default_value = 0.52
        nt.links.new(ramp.outputs["Color"], mix_v.inputs["A"])
        nt.links.new(ramp_v.outputs["Color"], mix_v.inputs["B"])

        # AO drives both crevice darkening AND crevice wetness (matte powder on crests!)
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 10
        ao.inputs["Distance"].default_value = 0.022
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.68
        nt.links.new(mix_v.outputs["Result"], mix_ao.inputs["A"])
        nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

        # AO=0 (crevice) -> wet glossy; AO=1 (exposed crest) -> matte powdered
        mr_rough = nt.nodes.new("ShaderNodeMapRange")
        mr_rough.inputs["From Min"].default_value = 0.35
        mr_rough.inputs["From Max"].default_value = 0.92
        mr_rough.inputs["To Min"].default_value = rough_crevice
        mr_rough.inputs["To Max"].default_value = rough_crest
        nt.links.new(ao.outputs["AO"], mr_rough.inputs["Value"])
        nt.links.new(mr_rough.outputs["Result"], bsdf.inputs["Roughness"])

        mr_coat = nt.nodes.new("ShaderNodeMapRange")
        mr_coat.inputs["From Min"].default_value = 0.35
        mr_coat.inputs["From Max"].default_value = 0.92
        mr_coat.inputs["To Min"].default_value = coat_crevice
        mr_coat.inputs["To Max"].default_value = coat_crest
        nt.links.new(ao.outputs["AO"], mr_coat.inputs["Value"])
        nt.links.new(mr_coat.outputs["Result"], bsdf.inputs["Coat Weight"])

        _set_input(bsdf, "Coat Roughness", 0.06)
        _set_input(bsdf, "Subsurface Weight", sss_weight)
        _set_input(bsdf, "Subsurface Scale", sss_scale)
        _set_input(bsdf, "Subsurface Radius", sss_radius)
        _set_input(bsdf, "IOR", 1.42)

        mix_b = nt.nodes.new("ShaderNodeMix")
        mix_b.data_type = "FLOAT"
        mix_b.inputs["Factor"].default_value = 0.30
        nt.links.new(n1.outputs["Fac"], mix_b.inputs["A"])
        nt.links.new(vor.outputs["Distance"], mix_b.inputs["B"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.0018
        nt.links.new(mix_b.outputs["Result"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    # Heart: deep venous-crimson silicone, matte-powdered crests, glistening coronary grooves
    mats["heart_flesh"] = make_organ(
        "HeartSiliconeV2",
        (0.055, 0.007, 0.007), (0.145, 0.018, 0.015), (0.25, 0.042, 0.032),
        sss_weight=0.55, sss_scale=0.016, sss_radius=(1.0, 0.18, 0.14),
        rough_crest=0.52, rough_crevice=0.14, coat_crest=0.16, coat_crevice=0.94,
        bump_str=0.26, scale=42.0,
    )
    # Lungs: pale greyish-pink mottled visceral pleura, matte-powdered, wet fissures
    mats["lung_flesh"] = make_organ(
        "LungSiliconeV2",
        (0.085, 0.032, 0.030), (0.175, 0.072, 0.064), (0.28, 0.135, 0.118),
        sss_weight=0.62, sss_scale=0.018, sss_radius=(1.0, 0.28, 0.22),
        rough_crest=0.62, rough_crevice=0.20, coat_crest=0.08, coat_crevice=0.84,
        bump_str=0.30, scale=46.0,
    )
    # Gunky adipose flesh: yellowish-pink fatty translucency (SSS), glistening crevices, matte-powdered crests
    mats["gunky_flesh"] = make_organ(
        "GunkyAdiposeFleshV2",
        (0.11, 0.036, 0.022), (0.24, 0.105, 0.058), (0.38, 0.21, 0.115),
        sss_weight=0.72, sss_scale=0.022, sss_radius=(1.0, 0.42, 0.16),
        rough_crest=0.68, rough_crevice=0.12, coat_crest=0.08, coat_crevice=0.96,
        bump_str=0.36, scale=50.0,
    )
    # Under-perfused greyed-out dead throat tissue
    mats["throat_dead"] = make_organ(
        "ThroatUnderPerfusedV2",
        (0.065, 0.056, 0.058), (0.13, 0.108, 0.106), (0.20, 0.165, 0.158),
        sss_weight=0.22, sss_scale=0.008, sss_radius=(0.8, 0.5, 0.45),
        rough_crest=0.74, rough_crevice=0.34, coat_crest=0.04, coat_crevice=0.32,
        bump_str=0.28, scale=42.0,
    )
    # Torn fleshy eye collars / eyelids / X-stapled shroud (matte-powdered outer skin, wet tear-margin crevices)
    mats["eyelid_flesh"] = make_organ(
        "EyelidSocketFleshV2",
        (0.075, 0.022, 0.019), (0.165, 0.058, 0.048), (0.26, 0.115, 0.090),
        sss_weight=0.60, sss_scale=0.013, sss_radius=(1.0, 0.26, 0.18),
        rough_crest=0.68, rough_crevice=0.14, coat_crest=0.08, coat_crevice=0.90,
        bump_str=0.24, scale=58.0,
    )
    # Ribbed cartilage trachea
    mats["trachea_cartilage"] = make_organ(
        "TracheaCartilageV2",
        (0.14, 0.105, 0.078), (0.25, 0.195, 0.145), (0.36, 0.29, 0.22),
        sss_weight=0.30, sss_scale=0.010, sss_radius=(1.0, 0.55, 0.35),
        rough_crest=0.58, rough_crevice=0.26, coat_crest=0.08, coat_crevice=0.45,
        bump_str=0.24, scale=36.0,
    )

    # 6. Amber-yellow serous seepage at flesh-metal junctions (B4-serous per ART_DIRECTION.md)
    m = _new_mat("SerousAmberSeepage")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.36, 0.20, 0.032, 1.0))
    _set_input(bsdf, "Roughness", 0.09)
    _set_input(bsdf, "Transmission Weight", 0.68)
    _set_input(bsdf, "IOR", 1.41)
    _set_input(bsdf, "Coat Weight", 0.96)
    _set_input(bsdf, "Coat Roughness", 0.03)
    _set_input(bsdf, "Subsurface Weight", 0.25)
    _set_input(bsdf, "Subsurface Scale", 0.008)
    mats["serous_amber"] = m

    # 7. Frosted laboratory sight-glass supply main & dark smoked return main (NO gaming-PC gloss!)
    m = _new_mat("FrostedLabGlassSupply")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_frost = nt.nodes.new("ShaderNodeTexNoise")
    n_frost.inputs["Scale"].default_value = 34.0
    n_frost.inputs["Detail"].default_value = 10.0
    n_frost.inputs["Roughness"].default_value = 0.72
    nt.links.new(geom.outputs["Position"], n_frost.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.86, 0.85, 0.82, 1.0))
    _set_input(bsdf, "IOR", 1.49)
    _set_input(bsdf, "Transmission Weight", 0.88)
    _set_input(bsdf, "Coat Weight", 0.25)
    _set_input(bsdf, "Coat Roughness", 0.14)
    mr_f = nt.nodes.new("ShaderNodeMapRange")
    mr_f.inputs["To Min"].default_value = 0.15
    mr_f.inputs["To Max"].default_value = 0.34
    nt.links.new(n_frost.outputs["Fac"], mr_f.inputs["Value"])
    nt.links.new(mr_f.outputs["Result"], bsdf.inputs["Roughness"])
    bump_f = nt.nodes.new("ShaderNodeBump")
    bump_f.inputs["Strength"].default_value = 0.07
    bump_f.inputs["Distance"].default_value = 0.0004
    nt.links.new(n_frost.outputs["Fac"], bump_f.inputs["Height"])
    nt.links.new(bump_f.outputs["Normal"], bsdf.inputs["Normal"])
    mats["clear_pipe"] = m

    m = _new_mat("SmokedReturnGlass")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_sm = nt.nodes.new("ShaderNodeTexNoise")
    n_sm.inputs["Scale"].default_value = 30.0
    n_sm.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], n_sm.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.20, 0.17, 0.18, 1.0))
    _set_input(bsdf, "IOR", 1.49)
    _set_input(bsdf, "Transmission Weight", 0.72)
    _set_input(bsdf, "Coat Weight", 0.20)
    _set_input(bsdf, "Coat Roughness", 0.18)
    mr_sm = nt.nodes.new("ShaderNodeMapRange")
    mr_sm.inputs["To Min"].default_value = 0.18
    mr_sm.inputs["To Max"].default_value = 0.36
    nt.links.new(n_sm.outputs["Fac"], mr_sm.inputs["Value"])
    nt.links.new(mr_sm.outputs["Result"], bsdf.inputs["Roughness"])
    mats["smoked_pipe"] = m

    # Deep oxblood arterial fluid (NO fake neon emission!)
    m = _new_mat("FluidArterialOxblood")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.20, 0.006, 0.005, 1.0))
    _set_input(bsdf, "Roughness", 0.12)
    _set_input(bsdf, "Subsurface Weight", 0.45)
    _set_input(bsdf, "Subsurface Scale", 0.012)
    _set_input(bsdf, "Transmission Weight", 0.25)
    mats["fluid_artery"] = m

    m = _new_mat("FluidVenousDark")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.045, 0.003, 0.007, 1.0))
    _set_input(bsdf, "Roughness", 0.14)
    _set_input(bsdf, "Subsurface Weight", 0.18)
    _set_input(bsdf, "Transmission Weight", 0.10)
    mats["fluid_vein"] = m

    mats["vessel_artery"] = make_organ(
        "VesselArteryV2",
        (0.095, 0.005, 0.005), (0.19, 0.011, 0.009), (0.30, 0.022, 0.018),
        sss_weight=0.45, sss_scale=0.008,
        rough_crest=0.38, rough_crevice=0.12, coat_crest=0.28, coat_crevice=0.95,
        bump_str=0.16, scale=65.0,
    )
    mats["vessel_vein"] = make_organ(
        "VesselVeinV2",
        (0.024, 0.004, 0.010), (0.055, 0.009, 0.020), (0.10, 0.018, 0.036),
        sss_weight=0.25, sss_scale=0.006,
        rough_crest=0.42, rough_crevice=0.14, coat_crest=0.24, coat_crevice=0.88,
        bump_str=0.16, scale=65.0,
    )

    # 8. Restrained Blood (PV19 Alizarin + PBr7 Burnt Umber — dark oxblood, mostly matte dried)
    m = _new_mat("BloodDriedOxblood")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.026, 0.0032, 0.0025, 1.0))
    _set_input(bsdf, "Roughness", 0.78)
    _set_input(bsdf, "Coat Weight", 0.08)
    _set_input(bsdf, "Coat Roughness", 0.38)
    mats["blood_dried"] = m

    m = _new_mat("BloodFreshSurgical")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.085, 0.0025, 0.0020, 1.0))
    _set_input(bsdf, "Roughness", 0.04)
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.015)
    _set_input(bsdf, "Subsurface Weight", 0.22)
    _set_input(bsdf, "Subsurface Scale", 0.005)
    mats["blood_fresh"] = m

    # 9. Realistic 24mm Acrylic Doll-Eye & Macro Photo-Iris Materials
    m = _new_mat("EyeScleraRealistic")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Fine red capillary veins stronger near the back/equator of sclera
    vor_v = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_v.feature = "DISTANCE_TO_EDGE"
    vor_v.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], vor_v.inputs["Vector"])

    ramp_vein = nt.nodes.new("ShaderNodeValToRGB")
    ramp_vein.color_ramp.elements[0].position = 0.0
    ramp_vein.color_ramp.elements[0].color = (0.48, 0.14, 0.12, 1.0)
    ramp_vein.color_ramp.elements[1].position = 0.055
    ramp_vein.color_ramp.elements[1].color = (0.76, 0.72, 0.65, 1.0)
    nt.links.new(vor_v.outputs["Distance"], ramp_vein.inputs["Fac"])

    # Slight yellowish-pink organic tinting
    n_sc = nt.nodes.new("ShaderNodeTexNoise")
    n_sc.inputs["Scale"].default_value = 85.0
    n_sc.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], n_sc.inputs["Vector"])
    mix_sc = nt.nodes.new("ShaderNodeMix")
    mix_sc.data_type = "RGBA"
    mix_sc.inputs["Factor"].default_value = 0.22
    mix_sc.inputs["B"].default_value = (0.58, 0.45, 0.39, 1.0)
    nt.links.new(ramp_vein.outputs["Color"], mix_sc.inputs["A"])
    nt.links.new(mix_sc.outputs["Result"], bsdf.inputs["Base Color"])

    _set_input(bsdf, "Roughness", 0.06)
    _set_input(bsdf, "Subsurface Weight", 0.42)
    _set_input(bsdf, "Subsurface Scale", 0.005)
    _set_input(bsdf, "Subsurface Radius", (1.0, 0.35, 0.25))
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.012)
    mats["eye_sclera"] = m

    def make_realistic_iris(name, col_collarette, col_stroma, col_limbus, cloudy=False):
        """Object-space radial fibrous iris shader (collarette + stroma + dark limbal ring)."""
        m = _new_mat(name)
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")

        # Separate local X, Y on the iris disc (iris disc has radius ~1.0 in local XY after normalization)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

        # Radial distance r = length(x, y, 0)
        comb_xy = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep.outputs["X"], comb_xy.inputs["X"])
        nt.links.new(sep.outputs["Y"], comb_xy.inputs["Y"])

        vlen = nt.nodes.new("ShaderNodeVectorMath")
        vlen.operation = "LENGTH"
        nt.links.new(comb_xy.outputs["Vector"], vlen.inputs[0])

        # Normalized radial vector for radial fiber streaks!
        vnorm = nt.nodes.new("ShaderNodeVectorMath")
        vnorm.operation = "NORMALIZE"
        nt.links.new(comb_xy.outputs["Vector"], vnorm.inputs[0])

        # Stretch noise along radial direction (high angular freq, low radial freq)
        vscale = nt.nodes.new("ShaderNodeVectorMath")
        vscale.operation = "SCALE"
        vscale.inputs["Scale"].default_value = 18.0
        nt.links.new(vnorm.outputs["Vector"], vscale.inputs[0])

        vadd = nt.nodes.new("ShaderNodeVectorMath")
        vadd.operation = "ADD"
        nt.links.new(vscale.outputs["Vector"], vadd.inputs[0])
        nt.links.new(comb_xy.outputs["Vector"], vadd.inputs[1])

        n_fib = nt.nodes.new("ShaderNodeTexNoise")
        n_fib.inputs["Scale"].default_value = 3.2
        n_fib.inputs["Detail"].default_value = 12.0
        n_fib.inputs["Roughness"].default_value = 0.72
        n_fib.inputs["Distortion"].default_value = 0.45
        nt.links.new(vadd.outputs["Vector"], n_fib.inputs["Vector"])

        # Normalize r (iris disc radius is ~6.0-8.0 mm in local board mm -> normalize around 7.0)
        mr_r = nt.nodes.new("ShaderNodeMapRange")
        mr_r.inputs["From Min"].default_value = 0.0
        mr_r.inputs["From Max"].default_value = 7.5
        mr_r.inputs["To Min"].default_value = 0.0
        mr_r.inputs["To Max"].default_value = 1.0
        nt.links.new(vlen.outputs["Value"], mr_r.inputs["Value"])

        # Radial zone ramp: collarette -> stroma -> dark limbal ring
        ramp_rad = nt.nodes.new("ShaderNodeValToRGB")
        ramp_rad.color_ramp.elements[0].position = 0.30
        ramp_rad.color_ramp.elements[0].color = (*col_collarette, 1.0)
        e_mid = ramp_rad.color_ramp.elements.new(0.58)
        e_mid.color = (*col_stroma, 1.0)
        ramp_rad.color_ramp.elements[2].position = 0.88
        ramp_rad.color_ramp.elements[2].color = (*col_limbus, 1.0)
        nt.links.new(mr_r.outputs["Result"], ramp_rad.inputs["Fac"])

        # Modulate radial color with fine fibrous stroma streaks
        ramp_fib = nt.nodes.new("ShaderNodeValToRGB")
        ramp_fib.color_ramp.elements[0].position = 0.25
        ramp_fib.color_ramp.elements[0].color = (0.42, 0.42, 0.42, 1.0)
        ramp_fib.color_ramp.elements[1].position = 0.78
        ramp_fib.color_ramp.elements[1].color = (1.35, 1.30, 1.22, 1.0)
        nt.links.new(n_fib.outputs["Fac"], ramp_fib.inputs["Fac"])

        mix_f = nt.nodes.new("ShaderNodeMix")
        mix_f.data_type = "RGBA"
        mix_f.blend_type = "MULTIPLY"
        mix_f.inputs["Factor"].default_value = 0.85
        nt.links.new(ramp_rad.outputs["Color"], mix_f.inputs["A"])
        nt.links.new(ramp_fib.outputs["Color"], mix_f.inputs["B"])

        if cloudy:
            # Milky cataract haze over REV4
            mix_cl = nt.nodes.new("ShaderNodeMix")
            mix_cl.data_type = "RGBA"
            mix_cl.inputs["Factor"].default_value = 0.42
            mix_cl.inputs["B"].default_value = (0.34, 0.36, 0.35, 1.0)
            nt.links.new(mix_f.outputs["Result"], mix_cl.inputs["A"])
            nt.links.new(mix_cl.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(mix_f.outputs["Result"], bsdf.inputs["Base Color"])

        _set_input(bsdf, "Roughness", 0.42 if cloudy else 0.22)
        _set_input(bsdf, "Subsurface Weight", 0.12)
        _set_input(bsdf, "Subsurface Scale", 0.002)

        bump_i = nt.nodes.new("ShaderNodeBump")
        bump_i.inputs["Strength"].default_value = 0.25
        bump_i.inputs["Distance"].default_value = 0.0005
        nt.links.new(n_fib.outputs["Fac"], bump_i.inputs["Height"])
        nt.links.new(bump_i.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    # Dominant: deep hazel-green reborn doll eye (warm amber collarette, deep green-grey stroma, dark limbal ring)
    mats["iris_dominant"] = make_realistic_iris(
        "IrisDominantAcrylic",
        col_collarette=(0.24, 0.16, 0.055),
        col_stroma=(0.075, 0.18, 0.14),
        col_limbus=(0.012, 0.032, 0.030),
    )
    # Crossed-Out: dark warm amber-brown reborn doll eye
    mats["iris_crossed"] = make_realistic_iris(
        "IrisCrossedAcrylic",
        col_collarette=(0.26, 0.12, 0.04),
        col_stroma=(0.13, 0.065, 0.028),
        col_limbus=(0.025, 0.012, 0.008),
    )
    # REV4: washed-out blue-grey macro iris with milky cataract cloudiness
    mats["iris_rev4"] = make_realistic_iris(
        "IrisREV4CloudyMacro",
        col_collarette=(0.22, 0.23, 0.21),
        col_stroma=(0.14, 0.19, 0.22),
        col_limbus=(0.04, 0.055, 0.065),
        cloudy=True,
    )
    # Hidden: pale watery grey-blue macro iris
    mats["iris_hidden"] = make_realistic_iris(
        "IrisHiddenMacro",
        col_collarette=(0.24, 0.22, 0.16),
        col_stroma=(0.16, 0.21, 0.24),
        col_limbus=(0.03, 0.045, 0.055),
    )

    m = _new_mat("EyePupil")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.001, 0.001, 0.002, 1.0))
    _set_input(bsdf, "Roughness", 0.02)
    mats["eye_pupil"] = m

    m = _new_mat("EyeCorneaAcrylic")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (1.0, 1.0, 1.0, 1.0))
    _set_input(bsdf, "Roughness", 0.008)
    _set_input(bsdf, "IOR", 1.49)  # optical acrylic dome
    _set_input(bsdf, "Transmission Weight", 0.99)
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.005)
    mats["eye_cornea"] = m

    # 10. Real black rubber O-ring belt & matte-black TPU pleated bellows
    m = _new_mat("RealBlackRubberBelt")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.012, 0.012, 0.014, 1.0))
    _set_input(bsdf, "Roughness", 0.68)
    _set_input(bsdf, "Coat Weight", 0.06)
    mats["rubber_belt"] = m

    m = _new_mat("TPURubberBellows")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.020, 0.019, 0.021, 1.0))
    _set_input(bsdf, "Roughness", 0.58)
    _set_input(bsdf, "Coat Weight", 0.08)
    mats["tpu_bellows"] = m

    # 11. Tarnished stamped brass/aluminium equipment tag (RM-8) & clinical paint marker
    mats["tag_tarnished"] = make_industrial_metal(
        "TarnishedEquipmentTag",
        (0.11, 0.085, 0.042), (0.22, 0.175, 0.095),
        wear_col=(0.30, 0.24, 0.13), rust_col=(0.05, 0.038, 0.022),
        rust_amt=0.45, rough_lo=0.42, rough_hi=0.68, metallic=0.82,
        noise_scale=75.0, bump_str=0.18, wear_strength=0.35,
    )

    m = _new_mat("EngravedTextDark")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.010, 0.010, 0.011, 1.0))
    _set_input(bsdf, "Roughness", 0.78)
    mats["engraved_dark"] = m

    m = _new_mat("PaintMarkerWhite")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.62, 0.60, 0.54, 1.0))  # slightly grime-dulled white industrial marker
    _set_input(bsdf, "Roughness", 0.62)
    mats["marker_white"] = m

    # 12. Pitch-black cavity interior (for dark inlets)
    m = _new_mat("DarkInletVoid")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.0015, 0.0015, 0.002, 1.0))
    _set_input(bsdf, "Roughness", 0.97)
    mats["inlet_void"] = m

    return mats
