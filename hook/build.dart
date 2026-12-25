import 'package:flutter_scene/build_hooks.dart';
import 'package:hooks/hooks.dart';

void main(List<String> args) async {
  await build(args, (input, output) async {
    // Compiles the .fmat shaders under assets/shaders/ (loaded by source path
    // with loadFmatMaterial). The .glb models are loaded at run time, so
    // flutter_scene's buildScenes is left out: it would ship them twice.
    await buildMaterials(buildInput: input, buildOutput: output);
  });
}
