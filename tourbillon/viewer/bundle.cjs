const fs = require("fs");
let js = require("esbuild").buildSync({
  entryPoints: ["viewer.js"],
  bundle: true,
  minify: true,
  write: false,
}).outputFiles[0].text;
fs.writeFileSync(
  "Escapement.html",
  fs
    .readFileSync("template.html", "utf8")
    .replace(
      "BUNDLE_PLACEHOLDER",
      () =>
        "/* " +
        fs.readFileSync("node_modules/three/LICENSE", "utf8") +
        " */\n" +
        js.replaceAll("</script", "<\\/script"),
    ),
);
