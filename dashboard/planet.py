
import streamlit as st
import streamlit.components.v1 as components


def render_planet(height=700):

    html = r"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            html, body {
                margin: 0;
                width: 100%;
                height: 100%;
                overflow: hidden;
                background: #101b29;
                font-family: Arial, sans-serif;
            }

            canvas {
                display: block;
            }

            #info {
                position: absolute;
                left: 22px;
                bottom: 22px;
                min-width: 210px;
                padding: 17px 20px;
                background: rgba(13, 25, 38, 0.94);
                border: 1px solid rgba(170, 200, 220, 0.2);
                border-radius: 12px;
                color: white;
                pointer-events: none;
                box-shadow: 0 8px 30px rgba(0,0,0,0.25);
            }

            #info h3 {
                margin: 0 0 8px;
                font-size: 17px;
                font-weight: 600;
            }

            #info p {
                margin: 0;
                color: #aab9c8;
                font-size: 12px;
                line-height: 1.6;
            }

            #hint {
                position: absolute;
                right: 22px;
                bottom: 25px;
                color: #b6c5d3;
                font-size: 11px;
                pointer-events: none;
            }
        </style>
    </head>

    <body>

    <div id="info">
        <h3>EcoWorld Ecosystem</h3>
        <p>Select a biome to inspect its environment.</p>
    </div>

    <div id="hint">
        Drag to rotate · Scroll to zoom
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

    <script>

        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x101b29);

        const camera = new THREE.PerspectiveCamera(
            38,
            window.innerWidth / window.innerHeight,
            0.1,
            100
        );

        camera.position.set(10, 11, 13);

        const renderer = new THREE.WebGLRenderer({
            antialias: true
        });

        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFSoftShadowMap;

        renderer.outputEncoding = THREE.sRGBEncoding;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.15;

        document.body.appendChild(renderer.domElement);

        // Lighting
        const hemisphere = new THREE.HemisphereLight(
            0xdcecff,
            0x354333,
            1.25
        );

        scene.add(hemisphere);

        const sunlight = new THREE.DirectionalLight(
            0xffe8c5,
            2.0
        );

        sunlight.position.set(-7, 14, 8);
        sunlight.castShadow = true;

        sunlight.shadow.mapSize.set(2048, 2048);
        sunlight.shadow.camera.left = -12;
        sunlight.shadow.camera.right = 12;
        sunlight.shadow.camera.top = 12;
        sunlight.shadow.camera.bottom = -12;

        scene.add(sunlight);

        // Background floor
        const floor = new THREE.Mesh(
            new THREE.PlaneGeometry(100, 100),
            new THREE.MeshStandardMaterial({
                color: 0x101b29,
                roughness: 1
            })
        );

        floor.rotation.x = -Math.PI / 2;
        floor.position.y = -1;
        floor.receiveShadow = true;

        scene.add(floor);

        // Ocean
        const ocean = new THREE.Mesh(
            new THREE.CylinderGeometry(9, 9, 0.5, 128),
            new THREE.MeshStandardMaterial({
                color: 0x124765,
                roughness: 0.38,
                metalness: 0.08
            })
        );

        ocean.position.y = -0.48;
        ocean.receiveShadow = true;

        scene.add(ocean);

        // Island foundation
        const foundation = new THREE.Mesh(
            new THREE.CylinderGeometry(
                5.9,
                6.15,
                0.7,
                96
            ),
            new THREE.MeshStandardMaterial({
                color: 0x625744,
                roughness: 1
            })
        );

        foundation.position.y = -0.05;
        foundation.castShadow = true;
        foundation.receiveShadow = true;

        scene.add(foundation);

        // Biome definitions
        const biomes = {

            Mountain: {
                x: -2.7,
                z: -2.5,
                color: new THREE.Color(0x747f76),
                description: "High-altitude mountains with snow-covered peaks."
            },

            Forest: {
                x: -3.0,
                z: 0.7,
                color: new THREE.Color(0x315b3d),
                description: "Dense forests supporting vegetation and wildlife."
            },

            Desert: {
                x: 2.7,
                z: -2.2,
                color: new THREE.Color(0xb18c58),
                description: "Dry sandy terrain with limited water availability."
            },

            Grassland: {
                x: 0,
                z: 0,
                color: new THREE.Color(0x819453),
                description: "Open grasslands supporting diverse wildlife."
            },

            Wetland: {
                x: 2.8,
                z: 1.8,
                color: new THREE.Color(0x567b66),
                description: "Water-rich habitats containing marsh vegetation."
            },

            Ocean: {
                x: 0,
                z: -7.4,
                color: new THREE.Color(0x124765),
                description: "Marine ecosystems containing aquatic life."
            }
        };

        const biomeNames = Object.keys(biomes);

        // Deterministic noise
        function hash(x, z) {
            const value = Math.sin(x * 127.1 + z * 311.7)
                * 43758.5453;

            return value - Math.floor(value);
        }

        function noise(x, z) {

            const ix = Math.floor(x);
            const iz = Math.floor(z);

            const fx = x - ix;
            const fz = z - iz;

            const a = hash(ix, iz);
            const b = hash(ix + 1, iz);
            const c = hash(ix, iz + 1);
            const d = hash(ix + 1, iz + 1);

            const sx = fx * fx * (3 - 2 * fx);
            const sz = fz * fz * (3 - 2 * fz);

            return THREE.MathUtils.lerp(
                THREE.MathUtils.lerp(a, b, sx),
                THREE.MathUtils.lerp(c, d, sx),
                sz
            );
        }

        function terrainNoise(x, z) {

            return (
                noise(x * 0.8, z * 0.8) * 0.55 +
                noise(x * 2.2, z * 2.2) * 0.30 +
                noise(x * 5, z * 5) * 0.15
            );
        }

        function biomeAt(x, z) {

            let nearest = "Grassland";
            let nearestDistance = Infinity;

            for (const name of biomeNames) {

                if (name === "Ocean") continue;

                const b = biomes[name];

                const distance = Math.sqrt(
                    Math.pow(x - b.x, 2) +
                    Math.pow(z - b.z, 2)
                );

                if (distance < nearestDistance) {
                    nearestDistance = distance;
                    nearest = name;
                }
            }

            return nearest;
        }

        function terrainHeight(x, z, biome) {

            const n = terrainNoise(x, z);

            const heights = {
                Mountain: 0.38,
                Forest: 0.18,
                Desert: 0.13,
                Grassland: 0.15,
                Wetland: 0.10
            };

            let h = heights[biome] + n * 0.13;

            const distance = Math.sqrt(x * x + z * z);
            const edge = THREE.MathUtils.smoothstep(
                distance,
                4.9,
                5.9
            );

            h -= edge * 0.08;

            if (biome === "Mountain") {
                h += Math.max(0, n - 0.35) * 0.7;
            }

            return h;
        }

        // Continuous terrain mesh
        const vertices = [];
        const colours = [];
        const indices = [];

        const segments = 130;
        const size = 11.8;

        for (let iz = 0; iz <= segments; iz++) {

            for (let ix = 0; ix <= segments; ix++) {

                const x = (ix / segments - 0.5) * size;
                const z = (iz / segments - 0.5) * size;

                const distance = Math.sqrt(x * x + z * z);

                const edgeVariation =
                    noise(x * 1.5, z * 1.5) * 0.35;

                const boundary = 5.75 + edgeVariation;

                const biome = biomeAt(x, z);
                const height = terrainHeight(x, z, biome);

                vertices.push(x, height, z);

                const colour = biomes[biome].color.clone();

                const variation = (
                    terrainNoise(x * 1.4, z * 1.4) - 0.5
                ) * 0.13;

                colour.r += variation;
                colour.g += variation;
                colour.b += variation;

                const coast = THREE.MathUtils.smoothstep(
                    distance,
                    boundary - 0.25,
                    boundary
                );

                colour.lerp(new THREE.Color(0xb7a17a), coast);

                colours.push(colour.r, colour.g, colour.b);
            }
        }

        for (let iz = 0; iz < segments; iz++) {

            for (let ix = 0; ix < segments; ix++) {

                const a = iz * (segments + 1) + ix;
                const b = a + 1;
                const c = a + segments + 1;
                const d = c + 1;

                const x = (ix / segments - 0.5) * size;
                const z = (iz / segments - 0.5) * size;

                const distance = Math.sqrt(x * x + z * z);
                const boundary = 5.75 + noise(x * 1.5, z * 1.5) * 0.35;

                if (distance < boundary) {
                    indices.push(a, c, b);
                    indices.push(b, c, d);
                }
            }
        }

        const terrainGeometry = new THREE.BufferGeometry();

        terrainGeometry.setAttribute(
            "position",
            new THREE.Float32BufferAttribute(vertices, 3)
        );

        terrainGeometry.setAttribute(
            "color",
            new THREE.Float32BufferAttribute(colours, 3)
        );

        terrainGeometry.setIndex(indices);
        terrainGeometry.computeVertexNormals();

        const terrain = new THREE.Mesh(
            terrainGeometry,
            new THREE.MeshStandardMaterial({
                vertexColors: true,
                roughness: 0.95,
                metalness: 0
            })
        );

        terrain.receiveShadow = true;
        terrain.castShadow = true;

        scene.add(terrain);

        // Tree creation
        function createTree(x, z, scale, broadleaf = false) {

            const biome = biomeAt(x, z);
            const y = terrainHeight(x, z, biome) + 0.02;

            const trunk = new THREE.Mesh(
                new THREE.CylinderGeometry(
                    0.035 * scale,
                    0.06 * scale,
                    0.4 * scale,
                    7
                ),
                new THREE.MeshStandardMaterial({
                    color: 0x62452e,
                    roughness: 1
                })
            );

            trunk.position.set(x, y + 0.2 * scale, z);
            trunk.castShadow = true;

            scene.add(trunk);

            if (broadleaf) {

                const leaves = new THREE.Mesh(
                    new THREE.IcosahedronGeometry(
                        0.3 * scale,
                        1
                    ),
                    new THREE.MeshStandardMaterial({
                        color: 0x426f43,
                        roughness: 1
                    })
                );

                leaves.position.set(x, y + 0.55 * scale, z);
                leaves.scale.set(1, 1.15, 1);
                leaves.castShadow = true;

                scene.add(leaves);

            } else {

                for (let layer = 0; layer < 3; layer++) {

                    const leaves = new THREE.Mesh(
                        new THREE.ConeGeometry(
                            (0.23 - layer * 0.045) * scale,
                            0.52 * scale,
                            8
                        ),
                        new THREE.MeshStandardMaterial({
                            color: layer === 0 ? 0x315e3c : 0x426f49,
                            roughness: 1
                        })
                    );

                    leaves.position.set(
                        x,
                        y + (0.48 + layer * 0.23) * scale,
                        z
                    );

                    leaves.castShadow = true;
                    scene.add(leaves);
                }
            }
        }

        // Forest trees
        for (let i = 0; i < 125; i++) {

            const angle = i * 2.399;
            const radius = Math.sqrt(i / 125) * 1.75;

            const x = biomes.Forest.x + Math.cos(angle) * radius;
            const z = biomes.Forest.z + Math.sin(angle) * radius;

            if (biomeAt(x, z) === "Forest") {
                createTree(
                    x,
                    z,
                    0.8 + hash(i, 5) * 0.7,
                    i % 4 === 0
                );
            }
        }

        // Scattered grassland trees
        for (let i = 0; i < 17; i++) {

            const angle = i * 2.4;
            const radius = 0.5 + (i % 5) * 0.38;

            const x = Math.cos(angle) * radius;
            const z = Math.sin(angle) * radius;

            if (biomeAt(x, z) === "Grassland") {
                createTree(x, z, 0.65 + (i % 3) * 0.12, true);
            }
        }

        // Mountain peaks
        function createMountain(x, z, scale) {

            const biome = biomeAt(x, z);
            const y = terrainHeight(x, z, biome);

            const points = [];

            const count = 8;

            for (let i = 0; i < count; i++) {

                const angle = (i / count) * Math.PI * 2;
                const radius = scale * (0.75 + hash(i, x) * 0.3);

                points.push(
                    new THREE.Vector3(
                        Math.cos(angle) * radius,
                        0,
                        Math.sin(angle) * radius
                    )
                );
            }

            points.push(new THREE.Vector3(0, scale * 1.8, 0));

            const positions = [];

            for (let i = 0; i < count; i++) {

                const a = points[i];
                const b = points[(i + 1) % count];
                const peak = points[count];

                positions.push(
                    a.x, a.y, a.z,
                    b.x, b.y, b.z,
                    peak.x, peak.y, peak.z
                );
            }

            const geometry = new THREE.BufferGeometry();

            geometry.setAttribute(
                "position",
                new THREE.Float32BufferAttribute(positions, 3)
            );

            geometry.computeVertexNormals();

            const mountain = new THREE.Mesh(
                geometry,
                new THREE.MeshStandardMaterial({
                    color: 0x777d78,
                    roughness: 1,
                    flatShading: true,
                    side: THREE.DoubleSide
                })
            );

            mountain.position.set(x, y, z);
            mountain.castShadow = true;

            scene.add(mountain);

            const snow = new THREE.Mesh(
                new THREE.ConeGeometry(
                    scale * 0.25,
                    scale * 0.65,
                    8
                ),
                new THREE.MeshStandardMaterial({
                    color: 0xe1e6e5,
                    roughness: 1
                })
            );

            snow.position.set(
                x,
                y + scale * 1.45,
                z
            );

            snow.castShadow = true;
            scene.add(snow);
        }

        for (let i = 0; i < 13; i++) {

            const x = biomes.Mountain.x + (i % 4) * 0.55;
            const z = biomes.Mountain.z + Math.floor(i / 4) * 0.55;

            if (biomeAt(x, z) === "Mountain") {
                createMountain(x, z, 0.45 + hash(i, 9) * 0.3);
            }
        }

        // Desert dunes
        for (let i = 0; i < 8; i++) {

            const x = biomes.Desert.x + (i % 4) * 0.45 - 0.7;
            const z = biomes.Desert.z + Math.floor(i / 4) * 0.8;

            const dune = new THREE.Mesh(
                new THREE.SphereGeometry(0.75, 20, 12),
                new THREE.MeshStandardMaterial({
                    color: 0xb99664,
                    roughness: 1
                })
            );

            dune.scale.set(1.2, 0.16, 0.7);
            dune.position.set(
                x,
                terrainHeight(x, z, "Desert") + 0.04,
                z
            );

            dune.castShadow = true;
            scene.add(dune);
        }

        // Wetland pools
        for (let i = 0; i < 9; i++) {

            const angle = i * 2.399;
            const radius = 0.35 + (i % 4) * 0.32;

            const x = biomes.Wetland.x + Math.cos(angle) * radius;
            const z = biomes.Wetland.z + Math.sin(angle) * radius;

            if (biomeAt(x, z) !== "Wetland") continue;

            const pool = new THREE.Mesh(
                new THREE.CircleGeometry(
                    0.28 + (i % 3) * 0.08,
                    32
                ),
                new THREE.MeshStandardMaterial({
                    color: 0x367e88,
                    roughness: 0.25,
                    metalness: 0.1
                })
            );

            pool.rotation.x = -Math.PI / 2;
            pool.position.set(
                x,
                terrainHeight(x, z, "Wetland") + 0.025,
                z
            );

            scene.add(pool);

            createTree(x + 0.25, z + 0.1, 0.55, true);
        }

        // Biome selection areas
        const selectableAreas = [];

        for (const name of biomeNames) {

            const b = biomes[name];

            const hitArea = new THREE.Mesh(
                new THREE.SphereGeometry(
                    name === "Ocean" ? 1.2 : 1.05,
                    16,
                    16
                ),
                new THREE.MeshBasicMaterial({
                    transparent: true,
                    opacity: 0,
                    depthWrite: false
                })
            );

            hitArea.position.set(
                b.x,
                name === "Ocean" ? -0.1 : 0.55,
                b.z
            );

            hitArea.userData.biome = name;

            scene.add(hitArea);
            selectableAreas.push(hitArea);
        }

        // Controls
        const controls = new THREE.OrbitControls(
            camera,
            renderer.domElement
        );

        controls.enableDamping = true;
        controls.dampingFactor = 0.06;

        controls.enableZoom = true;
        controls.minDistance = 8;
        controls.maxDistance = 22;

        controls.maxPolarAngle = Math.PI / 2.05;
        controls.target.set(0, 0.1, 0);

        // Biome selection
        const raycaster = new THREE.Raycaster();
        const mouse = new THREE.Vector2();

        renderer.domElement.addEventListener("click", function(event) {

            const bounds = renderer.domElement.getBoundingClientRect();

            mouse.x = (
                (event.clientX - bounds.left) / bounds.width
            ) * 2 - 1;

            mouse.y = -(
                (event.clientY - bounds.top) / bounds.height
            ) * 2 + 1;

            raycaster.setFromCamera(mouse, camera);

            const hits = raycaster.intersectObjects(
                selectableAreas,
                false
            );

            if (!hits.length) return;

            const name = hits[0].object.userData.biome;

            document.getElementById("info").innerHTML = `
                <h3>${name} Biome</h3>
                <p>${biomes[name].description}</p>
            `;
        });

        // Animation
        function animate() {

            requestAnimationFrame(animate);

            controls.update();
            renderer.render(scene, camera);
        }

        animate();

        // Responsive sizing
        window.addEventListener("resize", function() {

            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();

            renderer.setSize(
                window.innerWidth,
                window.innerHeight
            );
        });

    </script>
    </body>
    </html>
    """

    components.html(
        html,
        height=height,
        scrolling=False
    )
