// Check both shipped GLBs without a renderer or network access.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { validateBytes } from "gltf-validator";
import { Box3, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

async function validate(path) {
  const data = await readFile(new URL(path, import.meta.url));
  const { issues } = await validateBytes(data, { uri: path });
  console.log(path, { errors: issues.numErrors, warnings: issues.numWarnings });
  assert.equal(issues.numErrors, 0, JSON.stringify(issues.messages));
  return data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength);
}

await validate("out/plate.glb");
const handle = await validate("../export-audit/out/asset.glb");
const { scene } = await new GLTFLoader().parseAsync(handle, "");
const size = new Box3().setFromObject(scene).getSize(new Vector3());
const mm = size.toArray().map(x => Math.round(x * 10000) / 10);
assert.deepEqual(mm, [29.6, 85.6, 29.6]); // glTF and Three.js use Y up.
console.log("PASS Three.js handle bounds (mm)", mm);
