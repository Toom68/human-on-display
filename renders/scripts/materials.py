"""W26 / R2 Art-Direction Cycles PBR materials for HUMAN ON DISPLAY v2 (W18b).

Uses World Position (meters) via ShaderNodeNewGeometry for world-scale grime/rust/flesh,
and Object Coordinates for radial fibrous acrylic doll-eye iris shaders.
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
    out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (360, 0)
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

    # 1. Dark matte industrial backing board (replaces 1970s vertical wood slats!)
    m = _new_mat("IndustrialChassisBoard")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 6.0
    n_macro.inputs["Detail"].default_value = 10.0
    n_macro.inputs["Roughness"].default_value = 0.72
    n_macro.inputs["Distortion"].default_value = 0.6
    nt.links.new(geom.outputs["Position"], n_macro.inputs["Vector"])

    n_micro = nt.nodes.new("ShaderNodeTexNoise")
    n_micro.inputs["Scale"].default_value = 95.0
    n_micro.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], n_micro.inputs["Vector"])

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.25
    ramp_c.color_ramp.elements[0].color = (0.008, 0.009, 0.011, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.80
    ramp_c.color_ramp.elements[1].color = (0.022, 0.023, 0.026, 1.0)
    nt.links.new(n_macro.outputs["Fac"], ramp_c.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = 0.055
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.90
    nt.links.new(ramp_c.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Matte sealed board with subtle oil-stained variation
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.62
    mr.inputs["To Max"].default_value = 0.92
    nt.links.new(n_macro.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    _set_input(bsdf, "Metallic", 0.08)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.001
    nt.links.new(n_micro.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["wood_board"] = m

    # 2. Continuous matte-black shadow-box frame perimeter (Kmart black + continuous black aluminium angle)
    m = _new_mat("MatteBlackShadowBoxFrame")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 65.0
    noise.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.011, 0.011, 0.013, 1.0))
    _set_input(bsdf, "Metallic", 0.32)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.34
    mr.inputs["To Max"].default_value = 0.48
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.0005
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["wood_frame"] = m

    # 3. Matte-black PETG housings / clamps / depth extension
    m = _new_mat("MatteBlackPETG")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 140.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.014, 0.014, 0.016, 1.0))
    _set_input(bsdf, "Roughness", 0.58)
    _set_input(bsdf, "Metallic", 0.05)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.0003
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["matte_black"] = m

    # 4. Dark charcoal gallery plaster wall
    m = _new_mat("GalleryWall")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.2
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.78
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (0.006, 0.007, 0.009, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.015, 0.016, 0.019, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    _set_input(bsdf, "Roughness", 0.92)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.0025
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["gallery_wall"] = m

    # 5. Industrial Metals: gunmetal with oil-grimed recesses + polished wear bands + dry rust scale
    def make_metal(
        name,
        base_lo,
        base_hi,
        rust_col,
        rust_amt,
        rough_lo,
        rough_hi,
        metallic=0.92,
        noise_scale=42.0,
        bump_str=0.22,
        ao_dist=0.020,
        ao_fac=0.84,
        hammered=False,
    ):
        m = _new_mat(name)
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        geom = nt.nodes.new("ShaderNodeNewGeometry")

        n1 = nt.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = noise_scale
        n1.inputs["Detail"].default_value = 12.0
        n1.inputs["Roughness"].default_value = 0.68
        nt.links.new(geom.outputs["Position"], n1.inputs["Vector"])

        n_rust = nt.nodes.new("ShaderNodeTexNoise")
        n_rust.inputs["Scale"].default_value = noise_scale * 0.42
        n_rust.inputs["Detail"].default_value = 10.0
        n_rust.inputs["Roughness"].default_value = 0.72
        n_rust.inputs["Distortion"].default_value = 1.1
        nt.links.new(geom.outputs["Position"], n_rust.inputs["Vector"])

        ramp_m = nt.nodes.new("ShaderNodeValToRGB")
        ramp_m.color_ramp.elements[0].position = 0.26
        ramp_m.color_ramp.elements[0].color = (*base_lo, 1.0)
        ramp_m.color_ramp.elements[1].position = 0.78
        ramp_m.color_ramp.elements[1].color = (*base_hi, 1.0)
        nt.links.new(n1.outputs["Fac"], ramp_m.inputs["Fac"])

        # Localized dry rust patches
        ramp_r = nt.nodes.new("ShaderNodeValToRGB")
        ramp_r.color_ramp.elements[0].position = max(0.08, 0.86 - rust_amt * 0.65)
        ramp_r.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        ramp_r.color_ramp.elements[1].position = min(0.96, 0.97 - rust_amt * 0.40)
        ramp_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(n_rust.outputs["Fac"], ramp_r.inputs["Fac"])

        mix_c = nt.nodes.new("ShaderNodeMix")
        mix_c.data_type = "RGBA"
        mix_c.inputs["B"].default_value = (*rust_col, 1.0)
        nt.links.new(ramp_r.outputs["Color"], mix_c.inputs["Factor"])
        nt.links.new(ramp_m.outputs["Color"], mix_c.inputs["A"])

        # Oil-grimed recesses via Ambient Occlusion
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = ao_dist
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = ao_fac
        nt.links.new(mix_c.outputs["Result"], mix_ao.inputs["A"])
        nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

        # Roughness: polished wear bands on open faces, matte rust/oil grime in patches
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough_lo
        mr.inputs["To Max"].default_value = rough_hi
        nt.links.new(n_rust.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        mm = nt.nodes.new("ShaderNodeMapRange")
        mm.inputs["To Min"].default_value = metallic
        mm.inputs["To Max"].default_value = 0.12
        nt.links.new(ramp_r.outputs["Color"], mm.inputs["Value"])
        nt.links.new(mm.outputs["Result"], bsdf.inputs["Metallic"])

        if hammered:
            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.feature = "F1"
            vor.inputs["Scale"].default_value = 155.0
            nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])
            mix_h = nt.nodes.new("ShaderNodeMix")
            mix_h.data_type = "FLOAT"
            mix_h.inputs["Factor"].default_value = 0.45
            nt.links.new(n1.outputs["Fac"], mix_h.inputs["A"])
            nt.links.new(vor.outputs["Distance"], mix_h.inputs["B"])
            height_out = mix_h.outputs["Result"]
        else:
            height_out = n1.outputs["Fac"]

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.0006
        nt.links.new(height_out, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    # Gunmetal gears with oil-grimed recesses + polished wear bands (NO steampunk bright brass!)
    mats["gear_deep"] = make_metal(
        "GearDeepGunmetal", (0.020, 0.022, 0.026), (0.058, 0.062, 0.068),
        (0.11, 0.036, 0.012), 0.36, 0.38, 0.78, 0.88, noise_scale=46.0, bump_str=0.22, ao_dist=0.024, ao_fac=0.88
    )
    mats["gear_mid"] = make_metal(
        "GearMidGunmetal", (0.042, 0.045, 0.052), (0.125, 0.130, 0.140),
        (0.14, 0.044, 0.014), 0.38, 0.24, 0.68, 0.91, noise_scale=44.0, bump_str=0.24, ao_dist=0.022, ao_fac=0.86
    )
    mats["gear_front"] = make_metal(
        "GearFrontWornSteel", (0.068, 0.072, 0.080), (0.21, 0.215, 0.225),
        (0.13, 0.040, 0.013), 0.28, 0.18, 0.52, 0.94, noise_scale=50.0, bump_str=0.20, ao_dist=0.018, ao_fac=0.82
    )
    # Heavily tarnished, oil-dulled industrial bronze/brass (only for barbs, escapement pallet, worm)
    mats["gear_brass"] = make_metal(
        "TarnishedIndustrialBrass", (0.085, 0.062, 0.028), (0.20, 0.145, 0.062),
        (0.055, 0.048, 0.022), 0.36, 0.28, 0.64, 0.88, noise_scale=48.0, bump_str=0.22
    )
    # Hammered, heat-blued, lightly rusted 6.3 mm mild steel ribs (RM-1)
    mats["rib_steel"] = make_metal(
        "BentBluedSteelRibs", (0.042, 0.048, 0.068), (0.165, 0.175, 0.205),
        (0.15, 0.045, 0.013), 0.26, 0.22, 0.52, 0.95, noise_scale=54.0, bump_str=0.28, hammered=True
    )
    # Real sheet-metal cover plates CP-1..3 (oxidised dark mild steel)
    mats["cover_plate"] = make_metal(
        "OxidisedSheetSteelPlate", (0.026, 0.029, 0.034), (0.088, 0.092, 0.100),
        (0.13, 0.042, 0.014), 0.34, 0.32, 0.68, 0.90, noise_scale=28.0, bump_str=0.24, ao_dist=0.030, ao_fac=0.85, hammered=True
    )
    mats["dark_plate"] = make_metal(
        "DarkSubPlate", (0.018, 0.020, 0.024), (0.048, 0.052, 0.058),
        (0.10, 0.032, 0.010), 0.30, 0.44, 0.78, 0.84, noise_scale=36.0, bump_str=0.20
    )
    # Real stainless steel jubilee clips (RM-4)
    mats["silver_hardware"] = make_metal(
        "StainlessJubileeSteel", (0.40, 0.42, 0.44), (0.68, 0.70, 0.72),
        (0.16, 0.07, 0.03), 0.10, 0.16, 0.32, 0.96, noise_scale=72.0, bump_str=0.10
    )
    # Blackened M3/M4 socket-head cap screws (RM-5)
    mats["black_oxide_bolt"] = make_metal(
        "BlackOxideSocketBolt", (0.018, 0.019, 0.022), (0.046, 0.048, 0.054),
        (0.14, 0.045, 0.014), 0.18, 0.24, 0.42, 0.92, noise_scale=85.0, bump_str=0.12
    )
    # Real matte-black steel jack/roller chain (RM-3)
    mats["steel_chain"] = make_metal(
        "OiledSteelChain", (0.028, 0.030, 0.034), (0.095, 0.098, 0.105),
        (0.13, 0.040, 0.012), 0.24, 0.24, 0.48, 0.94, noise_scale=64.0, bump_str=0.18
    )
    mats["rusted_staple"] = make_metal(
        "RustedStaple", (0.09, 0.028, 0.009), (0.20, 0.060, 0.018),
        (0.18, 0.038, 0.009), 0.88, 0.58, 0.88, 0.38, noise_scale=95.0, bump_str=0.30
    )
    # Oil-dulled aged crimson industrial valve wheel
    mats["valve_red"] = make_metal(
        "ValveAgedRed", (0.12, 0.014, 0.012), (0.24, 0.028, 0.022),
        (0.08, 0.022, 0.010), 0.48, 0.36, 0.72, 0.28, noise_scale=58.0, bump_str=0.24
    )
    # Tarnished stamped brass/aluminium equipment tag (RM-8: STOP TALKING)
    mats["plaque_metal"] = make_metal(
        "TarnishedEquipmentTag", (0.11, 0.088, 0.048), (0.22, 0.175, 0.095),
        (0.065, 0.042, 0.018), 0.42, 0.38, 0.70, 0.84, noise_scale=72.0, bump_str=0.22
    )

    # 6. Silicone Organ & Adipose Flesh Materials
    # Per ART_DIRECTION: matte-powdered silicone on broad surfaces; wet glaze ONLY in recessed crevices/folds!
    def make_organ(
        name,
        col_lo,
        col_mid,
        col_hi,
        sss_weight=0.58,
        sss_scale=0.015,
        rough_lo=0.34,
        rough_hi=0.56,
        coat_crevice=0.65,
        coat_rough=0.14,
        bump_str=0.28,
        scale=38.0,
        sss_radius=(1.0, 0.24, 0.16),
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

        # Fine sponge-stipple micro texture (kills plastic/foil look)
        n_pore = nt.nodes.new("ShaderNodeTexNoise")
        n_pore.inputs["Scale"].default_value = scale * 4.2
        n_pore.inputs["Detail"].default_value = 10.0
        n_pore.inputs["Roughness"].default_value = 0.75
        nt.links.new(geom.outputs["Position"], n_pore.inputs["Vector"])

        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = scale * 1.15
        nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])

        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.24
        ramp.color_ramp.elements[0].color = (*col_lo, 1.0)
        e_mid = ramp.color_ramp.elements.new(0.55)
        e_mid.color = (*col_mid, 1.0)
        ramp.color_ramp.elements[2].position = 0.84
        ramp.color_ramp.elements[2].color = (*col_hi, 1.0)
        nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])

        # Subtle capillary/fascia web from Voronoi edges
        ramp_v = nt.nodes.new("ShaderNodeValToRGB")
        ramp_v.color_ramp.elements[0].position = 0.0
        ramp_v.color_ramp.elements[0].color = (0.42, 0.16, 0.14, 1.0)
        ramp_v.color_ramp.elements[1].position = 0.12
        ramp_v.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(vor.outputs["Distance"], ramp_v.inputs["Fac"])

        mix_v = nt.nodes.new("ShaderNodeMix")
        mix_v.data_type = "RGBA"
        mix_v.blend_type = "MULTIPLY"
        mix_v.inputs["Factor"].default_value = 0.45
        nt.links.new(ramp.outputs["Color"], mix_v.inputs["A"])
        nt.links.new(ramp_v.outputs["Color"], mix_v.inputs["B"])

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = 0.022
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.62
        nt.links.new(mix_v.outputs["Result"], mix_ao.inputs["A"])
        nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

        # Roughness: matte-powdered on exposed domes, slightly glossier in crevices
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.30
        mr.inputs["From Max"].default_value = 0.92
        mr.inputs["To Min"].default_value = rough_lo
        mr.inputs["To Max"].default_value = rough_hi
        nt.links.new(ao.outputs["AO"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        # Selective wet coat ONLY in recessed crevices (inverted AO!)
        mc = nt.nodes.new("ShaderNodeMapRange")
        mc.inputs["From Min"].default_value = 0.35
        mc.inputs["From Max"].default_value = 0.90
        mc.inputs["To Min"].default_value = coat_crevice
        mc.inputs["To Max"].default_value = 0.08
        nt.links.new(ao.outputs["AO"], mc.inputs["Value"])
        nt.links.new(mc.outputs["Result"], bsdf.inputs["Coat Weight"])

        _set_input(bsdf, "Coat Roughness", coat_rough)
        _set_input(bsdf, "Subsurface Weight", sss_weight)
        _set_input(bsdf, "Subsurface Scale", sss_scale)
        _set_input(bsdf, "Subsurface Radius", sss_radius)
        _set_input(bsdf, "IOR", 1.42)

        mix_b = nt.nodes.new("ShaderNodeMix")
        mix_b.data_type = "FLOAT"
        mix_b.inputs["Factor"].default_value = 0.38
        nt.links.new(n1.outputs["Fac"], mix_b.inputs["A"])
        nt.links.new(n_pore.outputs["Fac"], mix_b.inputs["B"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.0016
        nt.links.new(mix_b.outputs["Result"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    mats["heart_flesh"] = make_organ(
        "HeartSilicone",
        (0.065, 0.009, 0.008), (0.165, 0.022, 0.018), (0.28, 0.048, 0.036),
        sss_weight=0.58, sss_scale=0.016, rough_lo=0.22, rough_hi=0.46,
        coat_crevice=0.82, coat_rough=0.09, bump_str=0.24, scale=42.0
    )
    mats["lung_flesh"] = make_organ(
        "LungSiliconeMattePowder",
        (0.095, 0.032, 0.030), (0.195, 0.072, 0.064), (0.30, 0.135, 0.118),
        sss_weight=0.64, sss_scale=0.018, rough_lo=0.38, rough_hi=0.60,
        coat_crevice=0.52, coat_rough=0.16, bump_str=0.22, scale=46.0
    )
    # Glistening adipose flesh with fatty yellow-ochre-pink translucency (SSS)
    mats["gunky_flesh"] = make_organ(
        "GunkyAdiposeFlesh",
        (0.13, 0.048, 0.026), (0.28, 0.135, 0.072), (0.44, 0.25, 0.135),
        sss_weight=0.72, sss_scale=0.022, rough_lo=0.18, rough_hi=0.42,
        coat_crevice=0.92, coat_rough=0.06, bump_str=0.32, scale=52.0,
        sss_radius=(1.0, 0.42, 0.18)
    )
    mats["throat_dead"] = make_organ(
        "ThroatUnderPerfused",
        (0.072, 0.062, 0.062), (0.145, 0.120, 0.115), (0.21, 0.175, 0.168),
        sss_weight=0.24, sss_scale=0.008, rough_lo=0.52, rough_hi=0.72,
        coat_crevice=0.18, coat_rough=0.28, bump_str=0.26, scale=44.0
    )
    mats["eyelid_flesh"] = make_organ(
        "EyelidFlesh",
        (0.095, 0.030, 0.024), (0.20, 0.072, 0.056), (0.31, 0.135, 0.105),
        sss_weight=0.56, sss_scale=0.012, rough_lo=0.26, rough_hi=0.48,
        coat_crevice=0.72, coat_rough=0.09, bump_str=0.20, scale=58.0
    )
    mats["trachea_cartilage"] = make_organ(
        "TracheaCartilage",
        (0.15, 0.115, 0.088), (0.26, 0.205, 0.158), (0.38, 0.31, 0.24),
        sss_weight=0.30, sss_scale=0.010, rough_lo=0.44, rough_hi=0.64,
        coat_crevice=0.25, coat_rough=0.22, bump_str=0.22, scale=36.0
    )

    # 7. Pipe Highway: Frosted lab sight-glass (NOT glossy PC watercooling) + smoked dark return main
    m = _new_mat("FrostedLabGlassPipe")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_frost = nt.nodes.new("ShaderNodeTexNoise")
    n_frost.inputs["Scale"].default_value = 32.0
    n_frost.inputs["Detail"].default_value = 8.0
    n_frost.inputs["Roughness"].default_value = 0.72
    nt.links.new(geom.outputs["Position"], n_frost.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.86, 0.87, 0.85, 1.0))
    _set_input(bsdf, "IOR", 1.49)
    _set_input(bsdf, "Transmission Weight", 0.90)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.14
    mr.inputs["To Max"].default_value = 0.34
    nt.links.new(n_frost.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    _set_input(bsdf, "Coat Weight", 0.18)
    _set_input(bsdf, "Coat Roughness", 0.14)
    mats["clear_pipe"] = m

    # Dark smoked/tinted laboratory return pipe (visually differentiates supply vs return!)
    m = _new_mat("SmokedReturnPipe")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_frost = nt.nodes.new("ShaderNodeTexNoise")
    n_frost.inputs["Scale"].default_value = 32.0
    n_frost.inputs["Detail"].default_value = 8.0
    nt.links.new(geom.outputs["Position"], n_frost.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.24, 0.20, 0.21, 1.0))
    _set_input(bsdf, "IOR", 1.49)
    _set_input(bsdf, "Transmission Weight", 0.70)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.18
    mr.inputs["To Max"].default_value = 0.38
    nt.links.new(n_frost.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    _set_input(bsdf, "Coat Weight", 0.14)
    mats["smoked_pipe"] = m

    # Deep oxblood arterial fluid (NO neon gaming-PC emission!)
    m = _new_mat("FluidArterialOxblood")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.24, 0.006, 0.005, 1.0))
    _set_input(bsdf, "Roughness", 0.12)
    _set_input(bsdf, "Subsurface Weight", 0.45)
    _set_input(bsdf, "Subsurface Scale", 0.012)
    _set_input(bsdf, "Transmission Weight", 0.22)
    mats["fluid_artery"] = m

    # Dark venous return fluid
    m = _new_mat("FluidVenousDark")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.032, 0.003, 0.006, 1.0))
    _set_input(bsdf, "Roughness", 0.14)
    _set_input(bsdf, "Subsurface Weight", 0.15)
    _set_input(bsdf, "Transmission Weight", 0.10)
    mats["fluid_vein"] = m

    mats["vessel_artery"] = make_organ(
        "VesselArtery",
        (0.11, 0.006, 0.006), (0.22, 0.012, 0.010), (0.34, 0.022, 0.018),
        sss_weight=0.45, sss_scale=0.008, rough_lo=0.22, rough_hi=0.40,
        coat_crevice=0.80, coat_rough=0.07, bump_str=0.16, scale=65.0
    )
    mats["vessel_vein"] = make_organ(
        "VesselVein",
        (0.025, 0.004, 0.010), (0.055, 0.009, 0.020), (0.10, 0.018, 0.035),
        sss_weight=0.25, sss_scale=0.006, rough_lo=0.24, rough_hi=0.42,
        coat_crevice=0.72, coat_rough=0.08, bump_str=0.16, scale=65.0
    )

    # 8. Restrained Blood (PV19 + PBr7 oxblood-sepia) + Amber Serous Seepage (B4-serous) + Machine Oil
    m = _new_mat("BloodDriedOxblood")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.030, 0.004, 0.003, 1.0))
    _set_input(bsdf, "Roughness", 0.78)
    _set_input(bsdf, "Coat Weight", 0.08)
    _set_input(bsdf, "Coat Roughness", 0.42)
    mats["blood_dried"] = m

    m = _new_mat("BloodFreshFocal")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.095, 0.0025, 0.002, 1.0))
    _set_input(bsdf, "Roughness", 0.04)
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.015)
    _set_input(bsdf, "Subsurface Weight", 0.25)
    _set_input(bsdf, "Subsurface Scale", 0.006)
    mats["blood_fresh"] = m

    # Translucent amber-yellow serous seepage at flesh-metal junctions (B4-serous)
    m = _new_mat("AmberSerousSeepage")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.48, 0.30, 0.055, 1.0))
    _set_input(bsdf, "Roughness", 0.05)
    _set_input(bsdf, "Transmission Weight", 0.78)
    _set_input(bsdf, "Subsurface Weight", 0.15)
    _set_input(bsdf, "Subsurface Scale", 0.005)
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.02)
    _set_input(bsdf, "IOR", 1.36)
    mats["serous_amber"] = m

    m = _new_mat("MachineOilGrime")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.009, 0.007, 0.005, 1.0))
    _set_input(bsdf, "Roughness", 0.16)
    _set_input(bsdf, "Coat Weight", 0.72)
    _set_input(bsdf, "Coat Roughness", 0.08)
    mats["machine_oil"] = m

    # 9. Realistic 24 mm Acrylic Doll-Eye Shaders (radial fibrous iris + collarette + dark limbal ring)
    m = _new_mat("EyeSclera")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 110.0
    noise.inputs["Detail"].default_value = 10.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 180.0
    nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.50, 0.39, 0.34, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.76, 0.72, 0.64, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    ramp_cap = nt.nodes.new("ShaderNodeValToRGB")
    ramp_cap.color_ramp.elements[0].position = 0.0
    ramp_cap.color_ramp.elements[0].color = (0.55, 0.16, 0.14, 1.0)
    ramp_cap.color_ramp.elements[1].position = 0.06
    ramp_cap.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vor.outputs["Distance"], ramp_cap.inputs["Fac"])

    mix_s = nt.nodes.new("ShaderNodeMix")
    mix_s.data_type = "RGBA"
    mix_s.blend_type = "MULTIPLY"
    mix_s.inputs["Factor"].default_value = 0.32
    nt.links.new(ramp.outputs["Color"], mix_s.inputs["A"])
    nt.links.new(ramp_cap.outputs["Color"], mix_s.inputs["B"])
    nt.links.new(mix_s.outputs["Result"], bsdf.inputs["Base Color"])

    _set_input(bsdf, "Roughness", 0.06)
    _set_input(bsdf, "Subsurface Weight", 0.40)
    _set_input(bsdf, "Subsurface Scale", 0.005)
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.012)
    mats["eye_sclera"] = m

    def make_radial_iris(name, col_collarette, col_stroma, col_limbal, cloudy=False):
        """Object-space radial fibrous iris shader (deep acrylic reborn doll eye look)."""
        m = _new_mat(name)
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]

        tc = nt.nodes.new("ShaderNodeTexCoord")
        # Radial distance r = length(Object.xy) normalized to iris radius (~8mm in board mm)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

        # Compute radial distance via Vector Math LENGTH on (x, y, 0)
        comb_xy = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep.outputs["X"], comb_xy.inputs["X"])
        nt.links.new(sep.outputs["Y"], comb_xy.inputs["Y"])

        vlen = nt.nodes.new("ShaderNodeVectorMath")
        vlen.operation = "LENGTH"
        nt.links.new(comb_xy.outputs["Vector"], vlen.inputs[0])

        # Normalize radius (iris mesh radius ~ 0.48 * eyeball_r ~ 6-8 mm)
        mr_r = nt.nodes.new("ShaderNodeMapRange")
        mr_r.inputs["From Min"].default_value = 2.0
        mr_r.inputs["From Max"].default_value = 8.6
        mr_r.inputs["To Min"].default_value = 0.0
        mr_r.inputs["To Max"].default_value = 1.0
        nt.links.new(vlen.outputs["Value"], mr_r.inputs["Value"])

        # Radial fiber streaks: normalize(x, y, 0) fed into high-frequency noise!
        vnorm = nt.nodes.new("ShaderNodeVectorMath")
        vnorm.operation = "NORMALIZE"
        nt.links.new(comb_xy.outputs["Vector"], vnorm.inputs[0])

        n_fibers = nt.nodes.new("ShaderNodeTexNoise")
        n_fibers.inputs["Scale"].default_value = 14.0
        n_fibers.inputs["Detail"].default_value = 12.0
        n_fibers.inputs["Roughness"].default_value = 0.65
        n_fibers.inputs["Distortion"].default_value = 0.35
        nt.links.new(vnorm.outputs["Vector"], n_fibers.inputs["Vector"])

        # Concentric 3-stop iris ramp: collarette -> stroma -> dark limbal ring
        ramp_rad = nt.nodes.new("ShaderNodeValToRGB")
        ramp_rad.color_ramp.elements[0].position = 0.14
        ramp_rad.color_ramp.elements[0].color = (*col_collarette, 1.0)
        e_mid = ramp_rad.color_ramp.elements.new(0.48)
        e_mid.color = (*col_stroma, 1.0)
        ramp_rad.color_ramp.elements[2].position = 0.90
        ramp_rad.color_ramp.elements[2].color = (*col_limbal, 1.0)
        nt.links.new(mr_r.outputs["Result"], ramp_rad.inputs["Fac"])

        # Modulate stroma with radial fibers
        ramp_f = nt.nodes.new("ShaderNodeValToRGB")
        ramp_f.color_ramp.elements[0].position = 0.25
        ramp_f.color_ramp.elements[0].color = (0.45, 0.45, 0.45, 1.0)
        ramp_f.color_ramp.elements[1].position = 0.78
        ramp_f.color_ramp.elements[1].color = (1.35, 1.35, 1.35, 1.0)
        nt.links.new(n_fibers.outputs["Fac"], ramp_f.inputs["Fac"])

        mix_f = nt.nodes.new("ShaderNodeMix")
        mix_f.data_type = "RGBA"
        mix_f.blend_type = "MULTIPLY"
        mix_f.inputs["Factor"].default_value = 0.72
        nt.links.new(ramp_rad.outputs["Color"], mix_f.inputs["A"])
        nt.links.new(ramp_f.outputs["Color"], mix_f.inputs["B"])
        nt.links.new(mix_f.outputs["Result"], bsdf.inputs["Base Color"])

        _set_input(bsdf, "Roughness", 0.38 if cloudy else 0.10)
        _set_input(bsdf, "Coat Weight", 0.35 if cloudy else 1.0)
        _set_input(bsdf, "Coat Roughness", 0.22 if cloudy else 0.012)

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.25
        bump.inputs["Distance"].default_value = 0.0005
        nt.links.new(n_fibers.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    mats["iris_dominant"] = make_radial_iris(
        "IrisDominantAcrylic",
        (0.28, 0.18, 0.07),   # warm golden-hazel collarette
        (0.08, 0.22, 0.18),   # deep natural slate-green stroma
        (0.012, 0.032, 0.035) # dark limbal ring
    )
    mats["iris_rev4"] = make_radial_iris(
        "IrisREV4Cloudy",
        (0.32, 0.34, 0.33),
        (0.18, 0.23, 0.25),
        (0.06, 0.08, 0.10),
        cloudy=True,
    )
    mats["iris_crossed"] = make_radial_iris(
        "IrisCrossedAcrylic",
        (0.26, 0.13, 0.05),
        (0.11, 0.055, 0.028),
        (0.025, 0.012, 0.010),
    )
    mats["iris_hidden"] = make_radial_iris(
        "IrisHiddenPale",
        (0.24, 0.26, 0.22),
        (0.14, 0.20, 0.24),
        (0.03, 0.045, 0.06),
    )

    m = _new_mat("EyePupil")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.002, 0.002, 0.003, 1.0))
    _set_input(bsdf, "Roughness", 0.015)
    _set_input(bsdf, "Coat Weight", 1.0)
    mats["eye_pupil"] = m

    m = _new_mat("EyeCornea")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (1.0, 1.0, 1.0, 1.0))
    _set_input(bsdf, "Roughness", 0.008)
    _set_input(bsdf, "IOR", 1.49)  # real acrylic dome IOR
    _set_input(bsdf, "Transmission Weight", 0.99)
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.006)
    mats["eye_cornea"] = m

    # 10. Real Matte-Black Rubber O-Ring Belt (RM-2) & TPU Bellows
    m = _new_mat("RealRubberBelt")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.014, 0.014, 0.015, 1.0))
    _set_input(bsdf, "Roughness", 0.80)
    _set_input(bsdf, "Metallic", 0.0)
    mats["rubber_belt"] = m

    m = _new_mat("TPURubberBellows")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.022, 0.022, 0.024, 1.0))
    _set_input(bsdf, "Roughness", 0.62)
    _set_input(bsdf, "Coat Weight", 0.08)
    mats["tpu_bellows"] = m

    # 11. Stamped dark tag text & weathered industrial paint marker
    m = _new_mat("EngravedTextDark")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.010, 0.010, 0.012, 1.0))
    _set_input(bsdf, "Roughness", 0.78)
    mats["engraved_dark"] = m

    m = _new_mat("PaintMarkerWhite")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.62, 0.60, 0.54, 1.0))
    _set_input(bsdf, "Roughness", 0.64)
    mats["marker_white"] = m

    # 12. Pitch-black cavity interior (for dark inlets)
    m = _new_mat("DarkInletVoid")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.001, 0.001, 0.001, 1.0))
    _set_input(bsdf, "Roughness", 1.0)
    _set_input(bsdf, "Specular IOR Level", 0.0)
    mats["inlet_void"] = m

    return mats
