# Painterly pass
- AC-1 Given a scene using blender:painterly_pass, when rendered in portrait or landscape, then the traveler and layered landscape remain visible.
- AC-2 Given a fixed seed, when time jumps forward and back, then camera, character pose and wind return to their previous values.
- AC-3 Given a shot, when haze and grain are zero, then the volume and grain stages are bypassed. Bloom uses the shared renderer.
- AC-4 Given the demo job, when rendered offline, then the existing Blender entry point writes numbered PNGs without network access.
