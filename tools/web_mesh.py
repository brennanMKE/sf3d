"""Turn the model into triangles for the web walkthrough.

Not a standalone script: after execute_file("sf3d.py"), paste this into the build123d MCP
server's execute() tool. It prints the path of a JSON file; see README.md for the next step.
The gate is always written lowered, because the page raises and lowers it itself.
"""
NAMES = """floor perimeter_walls interior_walls kitchen_wall mezzanine_floor mezzanine_wall stair
glazing doors big_restroom_door shop_door_frames shop_door_glass storefront_glass storefront_frame front_door_glass front_door_frame gate_housing
tile_ceiling ceiling_fascia closet_shelf closet_paint_cans closet_supplies closet_trash_bin fixtures
area_sewing area_wood_shop area_fab_lab area_machine_shop area_electronics
equip_riso equip_laser equip_knitting_machine equip_marble_table equip_tv equip_chair_storage
equip_loom""".split()
web = {}
for name, body in [(n, get_object(n)) for n in NAMES] + [("security_gate", gate_curtain)]:
    verts, tris = body.tessellate(2.0, 0.3)
    web[name] = {"v": [round(c) for p in verts for c in (p.X, p.Y, p.Z)], "t": [i for t in tris for i in t]}
print(save_json("sf3d_mesh", web))
