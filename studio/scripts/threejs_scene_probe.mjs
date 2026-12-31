#!/usr/bin/env node
/**
 * threejs_scene_probe.mjs — Deterministic purity & studio compliance probe for Three.js templates.
 * Checks: zero Date.now(), zero Math.random(), MX.template registration, shadow/toneMapping setup.
 * Usage: node studio/scripts/threejs_scene_probe.mjs explainer/html/templates/three_good_teacher.js
 */
import fs from 'node:fs';
import path from 'node:path';

const target = process.argv[2] || 'explainer/html/templates/three_good_teacher.js';
const abs = path.resolve(target);
const src = fs.readFileSync(abs, 'utf8');

const errors = [];
const checks = [];

if (/\bDate\.now\s*\(/.test(src)) errors.push('Non-deterministic Date.now() found');
else checks.push('no Date.now()');

if (/\bMath\.random\s*\(/.test(src)) errors.push('Non-deterministic Math.random() found');
else checks.push('no Math.random()');

if (!/MX\.template\s*\(/.test(src)) errors.push('Missing MX.template(...) registration');
else checks.push('MX.template registered');

if (!/ACESFilmicToneMapping/.test(src)) errors.push('Missing ACESFilmicToneMapping');
else checks.push('ACESFilmicToneMapping enabled');

if (!/BackSide/.test(src)) errors.push('Missing NPR BackSide ink outline material');
else checks.push('NPR BackSide ink outlines present');

const report = { file: target, ok: errors.length === 0, checks, errors };
console.log(JSON.stringify(report, null, 2));
process.exit(report.ok ? 0 : 1);
