Preview renderer (no Blender needed): a small C rasterizer + Python that draws the engine's own avatar meshes,
models, faces, textures, fonts and sounds. Edit REPO in engine.py / audio.py to your town-story-engine path.

    gcc -O3 -march=native -ffast-math -shared -fPIC -o libraster.so raster.c
    python audio.py                       # out/final_audio.wav
    python render.py 0,1,2,...,20         # one mp4 per shot in out/
    (concat out/shot00..20.mp4, then mux with out/final_audio.wav)
