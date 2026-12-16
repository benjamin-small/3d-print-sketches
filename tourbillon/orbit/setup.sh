set -eu
mj=$("$1" -c 'import mujoco,pathlib;print(pathlib.Path(mujoco.__file__).parent)')
clang -O3 -dynamiclib -I"$mj/include" solver.c "$mj"/libmujoco.*.dylib -Wl,-rpath,"$mj" -o "$2/solver.dylib"
