---
name: studio-05-3d-modeling
description: >-
  3D Modeling, Procedural Geometry, Character/Prop/Environment Asset Authoring &
  Bndrwe/bob `.pipe` DSL Modeling. Activate when creating or modifying 3D meshes
  in Blender (`bpy`), Three.js procedural geometry, or `Bndrwe/bob` `.pipe` prop
  scripts with watertight topology verification and GLB export.
---

# Department 05 — 3D Modeling

## Consolidated Roles (12)
Modeling Supervisor · 3D Character Modeler · 3D Environment Modeler · 3D Prop Modeler · Creature Modeler · Hard Surface Modeler · Organic Modeler · Digital Sculptor · Architectural Modeler · Retopology Artist · UV Mapping Artist · Procedural Modeling Artist

## Core Studio Mission
Construct clean, silhouette-driven, watertight 3D characters, metaphors, and studio props across **three complementary modeling paths**:
1. **Bndrwe/bob `.pipe` DSL (`studio/assets/bob_pipes/*.pipe`):** Agent-first ~1ms CSG/bevel/boolean modeling with instant JSON topology checks (watertightness, volume, bounding box, floating-part warnings) → exports `.glb` directly into Blender & Three.js!
2. **Blender Procedural `bpy` (`explainer/blender/good_teacher_npr.py`, `templates/gt_*.py`):** Beveled studio plinths, articulated Professor Nova, leverage fulcrum, compounding stairs, treadmill, crystalline iceberg, and optional `import_bob_glb()`.
3. **Three.js Procedural WebGL (`explainer/html/templates/three_good_teacher.js`):** Zero-download stylized Lathe/Capsule/Torus/Icosahedron meshes for instant 30/60fps rendering.

## Primary Commands & Use Cases
```bash
# Check Bndrwe/bob binary & bundled .pipe library
python -m explainer.bob_bridge check

# Validate & batch-export all Good Teacher .pipe props to GLB + PNG previews
python studio/scripts/bob_prop_pipeline.py

# Print compact Bob .pipe DSL grammar (~1,200 tokens)
python -m explainer.bob_bridge spec
```

## Modeling Quality Gates
- All `.pipe` props pass `bob_bridge.lint_pipe()` (and `bob eval --json` watertight check when installed).
- Every 3D silhouette reads clearly even at 240px mobile thumbnail width.
- Blender template params remain strictly Latin/digits (Marathi/Hindi text goes in captions/HTML).
