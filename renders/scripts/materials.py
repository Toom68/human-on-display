"""Procedural Cycles PBR materials for HUMAN ON DISPLAY.

Uses World Position (meters) via ShaderNodeNewGeometry so texture scales are
physically accurate regardless of BoardRoot's 0.001 mm-to-m parent scale.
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
    out.location = (700, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (320, 0)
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

    # 1. Dark stained timber backing board (vertical wood grain, grime, aged blood staining)
    m = _new_mat("DarkWoodBoard")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    # Vertical wood grain (stretched along world Z, tight along world X)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (42.0, 8.0, 4.5)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])

    wood_noise = nt.nodes.new("ShaderNodeTexNoise")
    wood_noise.inputs["Scale"].default_value = 3.2
    wood_noise.inputs["Detail"].default_value = 12.0
    wood_noise.inputs["Roughness"].default_value = 0.68
    wood_noise.inputs["Distortion"].default_value = 1.6
    nt.links.new(mp.outputs["Vector"], wood_noise.inputs["Vector"])

    # Broad grime & aged blood staining across board
    grime_noise = nt.nodes.new("ShaderNodeTexNoise")
    grime_noise.inputs["Scale"].default_value = 5.5
    grime_noise.inputs["Detail"].default_value = 9.0
    grime_noise.inputs["Roughness"].default_value = 0.72
    grime_noise.inputs["Distortion"].default_value = 0.8
    nt.links.new(geom.outputs["Position"], grime_noise.inputs["Vector"])

    ramp_w = nt.nodes.new("ShaderNodeValToRGB")
    ramp_w.color_ramp.elements[0].position = 0.22
    ramp_w.color_ramp.elements[0].color = (0.010, 0.007, 0.005, 1.0)
    ramp_w.color_ramp.elements[1].position = 0.80
    ramp_w.color_ramp.elements[1].color = (0.038, 0.024, 0.015, 1.0)
    nt.links.new(wood_noise.outputs["Fac"], ramp_w.inputs["Fac"])

    # Mix aged dried blood-brown stains into dark wood
    ramp_b = nt.nodes.new("ShaderNodeValToRGB")
    ramp_b.color_ramp.elements[0].position = 0.56
    ramp_b.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_b.color_ramp.elements[1].position = 0.78
    ramp_b.color_ramp.elements[1].color = (0.65, 0.65, 0.65, 1.0)
    nt.links.new(grime_noise.outputs["Fac"], ramp_b.inputs["Fac"])

    mix_stain = nt.nodes.new("ShaderNodeMix")
    mix_stain.data_type = "RGBA"
    mix_stain.inputs["B"].default_value = (0.022, 0.004, 0.003, 1.0)
    nt.links.new(ramp_b.outputs["Color"], mix_stain.inputs["Factor"])
    nt.links.new(ramp_w.outputs["Color"], mix_stain.inputs["A"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = 0.045
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(mix_stain.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness varies (oily patches slightly shinier, dry timber matte)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.45
    mr.inputs["To Max"].default_value = 0.82
    nt.links.new(grime_noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.0015
    nt.links.new(wood_noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["wood_board"] = m

    # 2. Kmart gel-stained dark walnut poster frame
    m = _new_mat("DarkWalnutFrame")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Distortion"].default_value = 1.1
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.015, 0.008, 0.005, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (0.052, 0.026, 0.014, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    _set_input(bsdf, "Roughness", 0.32)
    _set_input(bsdf, "Coat Weight", 0.30)
    _set_input(bsdf, "Coat Roughness", 0.22)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.001
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["wood_frame"] = m

    # 3. Matte-black 3D-printed depth extension / flange clamps / housings
    m = _new_mat("MatteBlackPETG")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 120.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    _set_input(bsdf, "Base Color", (0.015, 0.015, 0.018, 1.0))
    _set_input(bsdf, "Roughness", 0.56)
    _set_input(bsdf, "Metallic", 0.06)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["matte_black"] = m

    # 4. Dark charcoal gallery plaster wall
    m = _new_mat("GalleryWall")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.75
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (0.007, 0.007, 0.009, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.016, 0.016, 0.019, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    _set_input(bsdf, "Roughness", 0.90)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.0025
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["gallery_wall"] = m

    # Helper for weathered/rusted/oiled industrial metals (world-meter scale!)
    def make_metal(name, base_lo, base_hi, rust_col, rust_amt, rough_lo, rough_hi,
                   metallic=0.90, noise_scale=38.0, bump_str=0.22):
        m = _new_mat(name)
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        geom = nt.nodes.new("ShaderNodeNewGeometry")

        n1 = nt.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = noise_scale
        n1.inputs["Detail"].default_value = 12.0
        n1.inputs["Roughness"].default_value = 0.70
        nt.links.new(geom.outputs["Position"], n1.inputs["Vector"])

        n_rust = nt.nodes.new("ShaderNodeTexNoise")
        n_rust.inputs["Scale"].default_value = noise_scale * 0.45
        n_rust.inputs["Detail"].default_value = 10.0
        n_rust.inputs["Roughness"].default_value = 0.68
        n_rust.inputs["Distortion"].default_value = 0.9
        nt.links.new(geom.outputs["Position"], n_rust.inputs["Vector"])

        ramp_m = nt.nodes.new("ShaderNodeValToRGB")
        ramp_m.color_ramp.elements[0].position = 0.28
        ramp_m.color_ramp.elements[0].color = (*base_lo, 1.0)
        ramp_m.color_ramp.elements[1].position = 0.76
        ramp_m.color_ramp.elements[1].color = (*base_hi, 1.0)
        nt.links.new(n1.outputs["Fac"], ramp_m.inputs["Fac"])

        ramp_r = nt.nodes.new("ShaderNodeValToRGB")
        ramp_r.color_ramp.elements[0].position = max(0.05, 0.85 - rust_amt * 0.7)
        ramp_r.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        ramp_r.color_ramp.elements[1].position = min(0.95, 0.96 - rust_amt * 0.45)
        ramp_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(n_rust.outputs["Fac"], ramp_r.inputs["Fac"])

        mix_c = nt.nodes.new("ShaderNodeMix")
        mix_c.data_type = "RGBA"
        mix_c.inputs["B"].default_value = (*rust_col, 1.0)
        nt.links.new(ramp_r.outputs["Color"], mix_c.inputs["Factor"])
        nt.links.new(ramp_m.outputs["Color"], mix_c.inputs["A"])

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 10
        ao.inputs["Distance"].default_value = 0.018
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.78
        nt.links.new(mix_c.outputs["Result"], mix_ao.inputs["A"])
        nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough_lo
        mr.inputs["To Max"].default_value = rough_hi
        nt.links.new(n_rust.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        mm = nt.nodes.new("ShaderNodeMapRange")
        mm.inputs["To Min"].default_value = metallic
        mm.inputs["To Max"].default_value = 0.14
        nt.links.new(ramp_r.outputs["Color"], mm.inputs["Value"])
        nt.links.new(mm.outputs["Result"], bsdf.inputs["Metallic"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.0006
        nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    mats["gear_deep"] = make_metal(
        "GearDeepGunmetal", (0.032, 0.034, 0.038), (0.085, 0.088, 0.095),
        (0.12, 0.038, 0.014), 0.48, 0.36, 0.76, 0.88, noise_scale=45.0, bump_str=0.26
    )
    mats["gear_mid"] = make_metal(
        "GearMidRustedSteel", (0.075, 0.078, 0.085), (0.20, 0.20, 0.21),
        (0.17, 0.052, 0.016), 0.55, 0.28, 0.74, 0.90, noise_scale=42.0, bump_str=0.28
    )
    mats["gear_front"] = make_metal(
        "GearFrontBurnishedSteel", (0.11, 0.115, 0.125), (0.28, 0.29, 0.30),
        (0.15, 0.045, 0.015), 0.38, 0.22, 0.58, 0.92, noise_scale=48.0, bump_str=0.24
    )
    mats["gear_brass"] = make_metal(
        "GearAgedBrass", (0.14, 0.095, 0.035), (0.36, 0.26, 0.10),
        (0.06, 0.055, 0.025), 0.42, 0.26, 0.62, 0.90, noise_scale=44.0, bump_str=0.24
    )
    mats["rib_steel"] = make_metal(
        "RibcageForgedSteel", (0.09, 0.095, 0.105), (0.26, 0.27, 0.28),
        (0.16, 0.046, 0.014), 0.42, 0.26, 0.58, 0.93, noise_scale=52.0, bump_str=0.26
    )
    mats["dark_plate"] = make_metal(
        "DarkSubPlate", (0.020, 0.022, 0.025), (0.052, 0.055, 0.060),
        (0.10, 0.030, 0.010), 0.35, 0.44, 0.78, 0.82, noise_scale=36.0, bump_str=0.22
    )
    mats["silver_hardware"] = make_metal(
        "SilverHardware", (0.38, 0.39, 0.41), (0.65, 0.67, 0.69),
        (0.18, 0.08, 0.04), 0.15, 0.18, 0.38, 0.95, noise_scale=65.0, bump_str=0.14
    )
    mats["rusted_staple"] = make_metal(
        "RustedStaple", (0.10, 0.032, 0.010), (0.22, 0.065, 0.020),
        (0.18, 0.035, 0.008), 0.85, 0.58, 0.88, 0.35, noise_scale=90.0, bump_str=0.30
    )
    mats["valve_red"] = make_metal(
        "ValveRedPainted", (0.18, 0.018, 0.015), (0.36, 0.038, 0.028),
        (0.09, 0.025, 0.012), 0.45, 0.30, 0.68, 0.32, noise_scale=55.0, bump_str=0.24
    )

    # 5. Silicone Organ Materials (World-space mottled SSS + wet specular coat + organic bump)
    def make_organ(name, col_lo, col_mid, col_hi, sss_weight=0.55, sss_scale=0.014,
                   rough=0.24, coat=0.92, coat_rough=0.055, bump_str=0.32, scale=36.0):
        m = _new_mat(name)
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        geom = nt.nodes.new("ShaderNodeNewGeometry")

        n1 = nt.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = scale
        n1.inputs["Detail"].default_value = 11.0
        n1.inputs["Roughness"].default_value = 0.68
        n1.inputs["Distortion"].default_value = 1.4
        nt.links.new(geom.outputs["Position"], n1.inputs["Vector"])

        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = scale * 1.2
        nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])

        # 3-stop organic mottled color ramp (dark bruised veins -> mid tissue -> translucent highlight)
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (*col_lo, 1.0)
        e_mid = ramp.color_ramp.elements.new(0.55)
        e_mid.color = (*col_mid, 1.0)
        ramp.color_ramp.elements[2].position = 0.82
        ramp.color_ramp.elements[2].color = (*col_hi, 1.0)
        nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])

        # Subtle dark capillary veins from Voronoi edges
        ramp_v = nt.nodes.new("ShaderNodeValToRGB")
        ramp_v.color_ramp.elements[0].position = 0.0
        ramp_v.color_ramp.elements[0].color = (0.35, 0.12, 0.12, 1.0)
        ramp_v.color_ramp.elements[1].position = 0.14
        ramp_v.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(vor.outputs["Distance"], ramp_v.inputs["Fac"])

        mix_v = nt.nodes.new("ShaderNodeMix")
        mix_v.data_type = "RGBA"
        mix_v.blend_type = "MULTIPLY"
        mix_v.inputs["Factor"].default_value = 0.55
        nt.links.new(ramp.outputs["Color"], mix_v.inputs["A"])
        nt.links.new(ramp_v.outputs["Color"], mix_v.inputs["B"])

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 10
        ao.inputs["Distance"].default_value = 0.025
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.65
        nt.links.new(mix_v.outputs["Result"], mix_ao.inputs["A"])
        nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

        _set_input(bsdf, "Roughness", rough)
        _set_input(bsdf, "Subsurface Weight", sss_weight)
        _set_input(bsdf, "Subsurface Scale", sss_scale)
        _set_input(bsdf, "Subsurface Radius", (1.0, 0.22, 0.16))
        _set_input(bsdf, "Coat Weight", coat)
        _set_input(bsdf, "Coat Roughness", coat_rough)
        _set_input(bsdf, "IOR", 1.42)

        mix_b = nt.nodes.new("ShaderNodeMix")
        mix_b.data_type = "FLOAT"
        mix_b.inputs["Factor"].default_value = 0.30
        nt.links.new(n1.outputs["Fac"], mix_b.inputs["A"])
        nt.links.new(vor.outputs["Distance"], mix_b.inputs["B"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.0022
        nt.links.new(mix_b.outputs["Result"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    mats["heart_flesh"] = make_organ(
        "HeartSilicone",
        (0.08, 0.008, 0.008), (0.20, 0.022, 0.018), (0.34, 0.055, 0.042),
        sss_weight=0.52, sss_scale=0.016, rough=0.22, coat=0.95, coat_rough=0.05, bump_str=0.34, scale=38.0
    )
    mats["lung_flesh"] = make_organ(
        "LungSilicone",
        (0.11, 0.032, 0.030), (0.22, 0.075, 0.068), (0.36, 0.145, 0.125),
        sss_weight=0.60, sss_scale=0.018, rough=0.28, coat=0.82, coat_rough=0.13, bump_str=0.38, scale=42.0
    )
    mats["gunky_flesh"] = make_organ(
        "GunkyAdiposeFlesh",
        (0.12, 0.035, 0.025), (0.26, 0.105, 0.070), (0.42, 0.21, 0.13),
        sss_weight=0.68, sss_scale=0.020, rough=0.18, coat=0.98, coat_rough=0.04, bump_str=0.45, scale=48.0
    )
    mats["throat_dead"] = make_organ(
        "ThroatUnderPerfused",
        (0.08, 0.065, 0.065), (0.16, 0.125, 0.120), (0.24, 0.19, 0.18),
        sss_weight=0.25, sss_scale=0.008, rough=0.48, coat=0.28, coat_rough=0.24, bump_str=0.30, scale=40.0
    )
    mats["eyelid_flesh"] = make_organ(
        "EyelidFlesh",
        (0.09, 0.024, 0.022), (0.19, 0.062, 0.052), (0.31, 0.12, 0.095),
        sss_weight=0.55, sss_scale=0.012, rough=0.24, coat=0.82, coat_rough=0.08, bump_str=0.24, scale=55.0
    )
    mats["trachea_cartilage"] = make_organ(
        "TracheaCartilage",
        (0.18, 0.13, 0.095), (0.32, 0.24, 0.18), (0.46, 0.37, 0.28),
        sss_weight=0.32, sss_scale=0.010, rough=0.40, coat=0.35, coat_rough=0.18, bump_str=0.25, scale=34.0
    )

    # 6. Clear acrylic pipe + pulsing arterial & venous blood fluids
    m = _new_mat("ClearAcrylicPipe")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.94, 0.96, 0.99, 1.0))
    _set_input(bsdf, "Roughness", 0.035)
    _set_input(bsdf, "IOR", 1.49)
    _set_input(bsdf, "Transmission Weight", 0.97)
    _set_input(bsdf, "Coat Weight", 0.6)
    _set_input(bsdf, "Coat Roughness", 0.02)
    mats["clear_pipe"] = m

    m = _new_mat("FluidArterialRed")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.42, 0.009, 0.008, 1.0))
    _set_input(bsdf, "Roughness", 0.08)
    _set_input(bsdf, "Subsurface Weight", 0.55)
    _set_input(bsdf, "Subsurface Scale", 0.015)
    _set_input(bsdf, "Transmission Weight", 0.35)
    _set_input(bsdf, "Emission Color", (0.32, 0.007, 0.005, 1.0))
    _set_input(bsdf, "Emission Strength", 0.28)
    mats["fluid_artery"] = m

    m = _new_mat("FluidVenousDark")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.08, 0.004, 0.012, 1.0))
    _set_input(bsdf, "Roughness", 0.10)
    _set_input(bsdf, "Subsurface Weight", 0.25)
    _set_input(bsdf, "Transmission Weight", 0.15)
    mats["fluid_vein"] = m

    mats["vessel_artery"] = make_organ(
        "VesselArtery",
        (0.14, 0.006, 0.006), (0.28, 0.014, 0.012), (0.44, 0.028, 0.022),
        sss_weight=0.45, sss_scale=0.008, rough=0.16, coat=0.95, coat_rough=0.04, bump_str=0.18, scale=65.0
    )
    mats["vessel_vein"] = make_organ(
        "VesselVein",
        (0.03, 0.004, 0.012), (0.07, 0.010, 0.026), (0.13, 0.022, 0.045),
        sss_weight=0.28, sss_scale=0.006, rough=0.18, coat=0.90, coat_rough=0.05, bump_str=0.18, scale=65.0
    )

    # 7. Blood: dried matte black-brown vs fresh wet crimson
    m = _new_mat("BloodDried")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.038, 0.004, 0.003, 1.0))
    _set_input(bsdf, "Roughness", 0.74)
    _set_input(bsdf, "Coat Weight", 0.12)
    _set_input(bsdf, "Coat Roughness", 0.35)
    mats["blood_dried"] = m

    m = _new_mat("BloodFreshWet")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.14, 0.003, 0.003, 1.0))
    _set_input(bsdf, "Roughness", 0.05)
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.015)
    _set_input(bsdf, "Subsurface Weight", 0.25)
    _set_input(bsdf, "Subsurface Scale", 0.006)
    mats["blood_fresh"] = m

    # 8. Eyeball materials (veined sclera, detailed iris, pupil, glossy cornea)
    m = _new_mat("EyeSclera")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 95.0
    noise.inputs["Detail"].default_value = 10.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.48, 0.36, 0.30, 1.0)  # subtle bloodshot tint
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.72, 0.67, 0.58, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    _set_input(bsdf, "Roughness", 0.08)
    _set_input(bsdf, "Subsurface Weight", 0.35)
    _set_input(bsdf, "Subsurface Scale", 0.005)
    _set_input(bsdf, "Coat Weight", 1.0)
    _set_input(bsdf, "Coat Roughness", 0.015)
    mats["eye_sclera"] = m

    def make_iris(name, col_inner, col_outer, cloudy=False):
        m = _new_mat(name)
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        geom = nt.nodes.new("ShaderNodeNewGeometry")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 160.0
        noise.inputs["Detail"].default_value = 12.0
        noise.inputs["Distortion"].default_value = 1.2
        nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (*col_inner, 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (*col_outer, 1.0)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        _set_input(bsdf, "Roughness", 0.45 if cloudy else 0.12)
        _set_input(bsdf, "Coat Weight", 0.4 if cloudy else 1.0)
        _set_input(bsdf, "Coat Roughness", 0.22 if cloudy else 0.015)
        return m

    mats["iris_dominant"] = make_iris("IrisDominant", (0.10, 0.32, 0.26), (0.02, 0.09, 0.08))
    mats["iris_rev4"] = make_iris("IrisREV4Cloudy", (0.30, 0.32, 0.30), (0.14, 0.16, 0.15), cloudy=True)
    mats["iris_crossed"] = make_iris("IrisCrossed", (0.22, 0.13, 0.08), (0.06, 0.03, 0.02))
    mats["iris_trapped"] = make_iris("IrisTrapped", (0.14, 0.26, 0.22), (0.04, 0.08, 0.07))
    mats["iris_hidden"] = make_iris("IrisHidden", (0.34, 0.19, 0.08), (0.08, 0.04, 0.015))

    m = _new_mat("EyePupil")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.003, 0.003, 0.004, 1.0))
    _set_input(bsdf, "Roughness", 0.02)
    _set_input(bsdf, "Coat Weight", 1.0)
    mats["eye_pupil"] = m

    m = _new_mat("EyeCornea")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (1.0, 1.0, 1.0, 1.0))
    _set_input(bsdf, "Roughness", 0.012)
    _set_input(bsdf, "IOR", 1.38)
    _set_input(bsdf, "Transmission Weight", 0.98)
    mats["eye_cornea"] = m

    # 9. TPU rubber bellows / slipped drive belt
    m = _new_mat("TPURubberBellows")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.045, 0.036, 0.032, 1.0))
    _set_input(bsdf, "Roughness", 0.54)
    _set_input(bsdf, "Coat Weight", 0.15)
    mats["tpu_bellows"] = m

    # 10. Engraved plaque & industrial paint marker
    mats["plaque_metal"] = make_metal(
        "PlaqueBrushedSilver", (0.42, 0.43, 0.44), (0.60, 0.61, 0.62),
        (0.14, 0.10, 0.06), 0.16, 0.26, 0.44, 0.90, noise_scale=75.0, bump_str=0.14
    )

    m = _new_mat("EngravedTextDark")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.012, 0.012, 0.013, 1.0))
    _set_input(bsdf, "Roughness", 0.72)
    mats["engraved_dark"] = m

    m = _new_mat("PaintMarkerWhite")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.72, 0.70, 0.64, 1.0))
    _set_input(bsdf, "Roughness", 0.58)
    mats["marker_white"] = m

    # 11. Pitch-black cavity interior (for dark inlets)
    m = _new_mat("DarkInletVoid")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    _set_input(bsdf, "Base Color", (0.002, 0.002, 0.003, 1.0))
    _set_input(bsdf, "Roughness", 0.96)
    mats["inlet_void"] = m

    return mats
