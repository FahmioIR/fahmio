const fs = require("fs");
const path = require("path");

const workspaceRoot = path.resolve(__dirname, "..");
const pnpmRoot = path.join(workspaceRoot, "node_modules", ".pnpm");

function resolveSharp() {
  if (!fs.existsSync(pnpmRoot)) {
    throw new Error(`pnpm store not found: ${pnpmRoot}`);
  }

  const candidates = fs
    .readdirSync(pnpmRoot, { withFileTypes: true })
    .filter(
      (entry) =>
        entry.isDirectory() &&
        entry.name.startsWith("sharp@")
    )
    .map((entry) =>
      path.join(
        pnpmRoot,
        entry.name,
        "node_modules",
        "sharp"
      )
    )
    .filter((candidate) =>
      fs.existsSync(
        path.join(candidate, "package.json")
      )
    );

  if (candidates.length === 0) {
    throw new Error(
      "Sharp package exists in dependency graph but could not be located in pnpm store."
    );
  }

  candidates.sort().reverse();

  const selected = candidates[0];

  console.log(
    `Using Sharp: ${path.relative(workspaceRoot, selected)}`
  );

  return require(selected);
}

const sharp = resolveSharp();

const brandDir = path.join(
  workspaceRoot,
  "apps",
  "web",
  "public",
  "brand"
);

const source = path.join(
  brandDir,
  "fahmio-mark.svg"
);

async function render() {
  if (!fs.existsSync(source)) {
    throw new Error(
      `Canonical Fahmio mark not found: ${source}`
    );
  }

  const svg = fs.readFileSync(source);

  const outputs = [
    {
      width: 1254,
      height: 1254,
      path: path.join(
        brandDir,
        "fahmio-icon.png"
      ),
    },
    {
      width: 512,
      height: 512,
      path: path.join(
        brandDir,
        "fahmio-icon-512.png"
      ),
    },
    {
      width: 192,
      height: 192,
      path: path.join(
        brandDir,
        "fahmio-icon-192.png"
      ),
    },
    {
      width: 512,
      height: 512,
      path: path.join(
        workspaceRoot,
        "apps",
        "web",
        "app",
        "icon.png"
      ),
    },
    {
      width: 180,
      height: 180,
      path: path.join(
        workspaceRoot,
        "apps",
        "web",
        "app",
        "apple-icon.png"
      ),
    },
    {
      width: 512,
      height: 512,
      path: path.join(
        workspaceRoot,
        "apps",
        "web",
        "public",
        "fahmio-logo.png"
      ),
    },
  ];

  console.log(
    `Canonical source: ${path.relative(
      workspaceRoot,
      source
    )}`
  );

  for (const output of outputs) {
    await sharp(svg)
      .resize(output.width, output.height, {
        fit: "contain",
        position: "centre",
        withoutEnlargement: false,
      })
      .png({
        compressionLevel: 9,
      })
      .toFile(output.path);

    console.log(
      `Rendered ${path.relative(
        workspaceRoot,
        output.path
      )} ${output.width}x${output.height}`
    );
  }

  console.log(
    `Successfully rendered ${outputs.length} Fahmio brand assets.`
  );
}

render().catch((error) => {
  console.error(error);
  process.exit(1);
});
