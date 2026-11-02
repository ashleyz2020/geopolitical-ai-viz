// Bundles the parts of three.js that index.html (the chip page) uses into one plain script that sets window.THREE.
// A plain script (not an ES module) is what lets index.html (the chip page) work when opened straight from the file:
// browsers refuse to load ES modules from file:// pages.
// Build: cd scripts/chip && npm install && npm run three   (writes vendor/three/three.chip.min.js)
import * as THREE_CORE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';

window.THREE = Object.assign({}, THREE_CORE, {
  GLTFLoader, MeshoptDecoder, RoomEnvironment, EffectComposer, RenderPass, UnrealBloomPass, OutputPass, ShaderPass,
});
