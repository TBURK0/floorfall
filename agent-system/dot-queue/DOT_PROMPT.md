# Dot work pipeline (mandatory, run until ALL_DONE)

Repo: C:\Users\thoma\outside-the-wall . Nobody is available to answer questions: decide yourself, never stop to ask, never end your turn while work remains.

Loop forever:
1. Run `python agent-system/dot-queue/check_queue.py --next` (status = files on disk; you cannot tick anything by hand).
2. It prints the NEXT job, brief, output dir and what is MISSING. Do that job completely in one sitting. Write every deliverable into the output dir it names (blender/dot_queue_out/<job_id>/).
3. Re-run the script. If the job is still missing files, fix it. Only when DONE count rises move on. Immediately start the next job.
4. Stop ONLY when the script prints ALL_DONE.

Rules (absolute):
- Source order: (a) existing free CC0 / public-domain meshes and PBR textures online (Poly Haven, ambientCG, Quaternius, Kenney, OpenGameArt CC0, Sketchfab CC0 only), tuned in Blender; (b) only if none fits, model from scratch. Write every source URL + license in SOURCE.md in the job folder.
- Quality target: indistinguishable from real life at close range: high-poly hero meshes for anything the player is near, bevels, wear, grime, clean UVs, 2k PBR (albedo, normal, roughness) textures, real-world scale (1 Blender unit = 1 m, Z up, FBX export with textures alongside).
- Theme: post-apocalyptic, overgrown, ruined concrete/brick, dark green smoggy mood, desaturated, pale-yellow light only, very few lit sources, moss/vines, wet floors, rust. NO neon, no saturated colors.
- Blender 5.2 headless: "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P script.py . Keep scripts in the job folder.
- Each job needs preview PNG renders (name them preview_*.png) so quality can be reviewed. Look at them yourself and redo if they look cheap/blocky/flat.
- Do not edit anything outside blender/dot_queue_out/ . No commits, no uploads, no installs of paid software.
- Quality over speed, but never idle: if a job is hard, ship the best version and move on; the next pass will refine.

## THEME (mandatory, re-read every job)
Read THEME.md in this folder before each job. The world is a collapsed, overgrown Kowloon-density megaslum ruin, not a normal neighbourhood. If a preview looks tidy, suburban, clean or generic, it fails: redo it grimmer, more improvised and more overgrown. Also revisit any earlier job whose preview looks too clean once the queue is ALL_DONE.
