/**
 * NETLAB Logic/IQ Visual Drawing Engine (powered by SVG.js)
 * Renders crisp 2D/3D geometric figures for Abstract & Spatial Reasoning:
 * - Raven 3x3 Matrices (shapes, fills, patterns, XOR grids, multi-rule rotation)
 * - Visual Sequences (rotation, translation, progressive dots, color toggles)
 * - 3D Spatial Reasoning (unfolded cube nets, isometric 3D cubes, 3D block stacks & orthographic views)
 * - Odd One Out (2D rotation vs mirror reflection, polygon-dot count rules)
 */
(function () {
    'use strict';

    const PALETTE = {
        bg: '#0f172a',
        cellBg: '#111c33',
        cellBorder: '#334155',
        qBg: 'rgba(6, 182, 212, 0.12)',
        qBorder: '#22d3ee',
        cyan: '#22d3ee',
        cyanDark: '#0e7490',
        amber: '#f59e0b',
        emerald: '#10b981',
        violet: '#a78bfa',
        rose: '#fb7185',
        white: '#f1f5f9',
        muted: '#64748b',
        slate: '#1e293b'
    };

    // Helper: create an SVG.js canvas inside container
    function createCanvas(container, w, h) {
        container.innerHTML = '';
        if (typeof window.SVG === 'function') {
            return window.SVG().addTo(container).size('100%', '100%').viewbox(0, 0, w, h);
        }
        // Fallback if CDN fails to load
        const ns = 'http://www.w3.org/2000/svg';
        const el = document.createElementNS(ns, 'svg');
        el.setAttribute('viewBox', `0 0 ${w} ${h}`);
        el.setAttribute('width', '100%');
        el.setAttribute('height', '100%');
        container.appendChild(el);
        return null;
    }

    // Add diagonal hatch pattern to an SVG.js doc
    function ensureHatchPattern(draw, id, color) {
        const existing = draw.findOne('#' + id);
        if (existing) return `url(#${id})`;
        const pat = draw.pattern(8, 8, (add) => {
            add.rect(8, 8).fill('transparent');
            add.line(0, 8, 8, 0).stroke({ color: color || PALETTE.cyan, width: 1.8 });
        }).id(id);
        return `url(#${pat.id()})`;
    }

    // Draw regular polygon centered at (cx, cy) with radius r and n sides
    function regularPolygonPoints(cx, cy, r, sides, startAngleDeg) {
        const pts = [];
        for (let i = 0; i < sides; i++) {
            const a = ((startAngleDeg || -90) + (360 / sides) * i) * (Math.PI / 180);
            pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
        }
        return pts;
    }

    // Draw a single shape primitive inside a cell (cx, cy, size)
    function drawShape(group, draw, spec, cx, cy, r) {
        const color = spec.color || PALETTE.cyan;
        let fill = 'none';
        if (spec.fill === 'solid') fill = color;
        else if (spec.fill === 'hatch') fill = ensureHatchPattern(draw, 'hatch-' + color.replace('#', ''), color);
        else if (spec.fill === 'soft') fill = color + '33';

        const stroke = { color: spec.strokeColor || color, width: spec.strokeWidth || 2.6, linejoin: 'round', linecap: 'round' };

        switch (spec.shape) {
            case 'circle':
                return group.circle(r * 2).center(cx, cy).fill(fill).stroke(stroke);
            case 'square':
                return group.rect(r * 1.75, r * 1.75).center(cx, cy).radius(3).fill(fill).stroke(stroke);
            case 'triangle': {
                const pts = regularPolygonPoints(cx, cy + r * 0.14, r * 1.15, 3, -90);
                return group.polygon(pts).fill(fill).stroke(stroke);
            }
            case 'pentagon': {
                const pts = regularPolygonPoints(cx, cy + r * 0.06, r * 1.08, 5, -90);
                return group.polygon(pts).fill(fill).stroke(stroke);
            }
            case 'hexagon': {
                const pts = regularPolygonPoints(cx, cy, r * 1.06, 6, -90);
                return group.polygon(pts).fill(fill).stroke(stroke);
            }
            case 'diamond': {
                const pts = regularPolygonPoints(cx, cy, r * 1.1, 4, -90);
                return group.polygon(pts).fill(fill).stroke(stroke);
            }
            default:
                return group.circle(r * 2).center(cx, cy).fill(fill).stroke(stroke);
        }
    }

    // Draw an arrow inside a cell pointing at angleDeg (0 = UP, 90 = RIGHT, 180 = DOWN, 270 = LEFT)
    function drawArrow(group, cx, cy, len, angleDeg, color) {
        const g = group.group();
        const col = color || PALETTE.cyan;
        const half = len * 0.45;
        g.line(cx, cy + half, cx, cy - half).stroke({ color: col, width: 3.4, linecap: 'round' });
        g.polyline([
            [cx - len * 0.24, cy - half + len * 0.24],
            [cx, cy - half],
            [cx + len * 0.24, cy - half + len * 0.24]
        ]).fill('none').stroke({ color: col, width: 3.4, linecap: 'round', linejoin: 'round' });
        if (angleDeg) g.rotate(angleDeg, cx, cy);
        return g;
    }

    // Render one cell payload into (x, y, size)
    function drawCellContent(draw, g, cell, x, y, size) {
        const cx = x + size / 2;
        const cy = y + size / 2;

        if (!cell || cell.questionMark) {
            g.rect(size, size).move(x, y).radius(10).fill(PALETTE.qBg).stroke({ color: PALETTE.qBorder, width: 2, dasharray: '5,4' });
            g.text('?').font({ family: 'Inter, sans-serif', size: size * 0.46, weight: 800, anchor: 'middle' })
                .fill(PALETTE.cyan).center(cx, cy);
            return;
        }

        // Cell frame
        g.rect(size, size).move(x, y).radius(10)
            .fill(cell.bg || PALETTE.cellBg)
            .stroke({ color: cell.border || PALETTE.cellBorder, width: 1.5 });

        switch (cell.kind) {
            case 'dial': {
                // Circle dial divided into 4 quadrants + rotating arrow + center dot
                const r = size * 0.36;
                g.circle(r * 2).center(cx, cy).fill('none').stroke({ color: '#334155', width: 1.5, dasharray: '3,3' });
                g.line(cx - r, cy, cx + r, cy).stroke({ color: '#1e293b', width: 1.2 });
                g.line(cx, cy - r, cx, cy + r).stroke({ color: '#1e293b', width: 1.2 });
                drawArrow(g, cx, cy, size * 0.56, cell.angle || 0, PALETTE.cyan);
                const dotFill = cell.dotFilled ? PALETTE.amber : PALETTE.cellBg;
                g.circle(12).center(cx, cy).fill(dotFill).stroke({ color: PALETTE.amber, width: 2.2 });
                break;
            }
            case 'shape': {
                drawShape(g, draw, cell, cx, cy, size * 0.28);
                break;
            }
            case 'grid2x2_dots': {
                // 2x2 outer corner dot + center dice dots (1..5)
                const pad = size * 0.14;
                const inner = size - pad * 2;
                g.rect(inner, inner).move(x + pad, y + pad).radius(6).fill('none').stroke({ color: '#334155', width: 1.4 });
                const corners = [
                    [x + pad + 11, y + pad + 11],
                    [x + size - pad - 11, y + pad + 11],
                    [x + size - pad - 11, y + size - pad - 11],
                    [x + pad + 11, y + size - pad - 11]
                ];
                const [bx, by] = corners[(cell.corner || 0) % 4];
                g.circle(13).center(bx, by).fill(PALETTE.cyan).stroke({ color: '#083344', width: 1.5 });

                // Dice-like center dots
                const d = size * 0.12;
                const diceMap = {
                    1: [[0, 0]],
                    2: [[-d, -d], [d, d]],
                    3: [[-d, -d], [0, 0], [d, d]],
                    4: [[-d, -d], [d, -d], [-d, d], [d, d]],
                    5: [[-d, -d], [d, -d], [0, 0], [-d, d], [d, d]]
                };
                const pts = diceMap[cell.count] || [];
                pts.forEach(([dx, dy]) => {
                    g.circle(7).center(cx + dx, cy + dy).fill(PALETTE.amber);
                });
                break;
            }
            case 'count_shapes': {
                // 1..5 shapes neatly laid out
                const n = cell.count || 1;
                const r = n <= 3 ? size * 0.115 : size * 0.095;
                const layouts = {
                    1: [[0, 0]],
                    2: [[-0.22, 0], [0.22, 0]],
                    3: [[-0.28, 0], [0, 0], [0.28, 0]],
                    4: [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]],
                    5: [[-0.24, -0.22], [0.24, -0.22], [0, 0], [-0.24, 0.22], [0.24, 0.22]]
                };
                (layouts[n] || layouts[1]).forEach(([fx, fy]) => {
                    drawShape(g, draw, { shape: cell.shape, fill: 'solid', color: cell.color, strokeWidth: 1.8 }, cx + fx * size, cy + fy * size, r);
                });
                break;
            }
            case 'xor2x2': {
                // 2x2 binary tile grid for Raven XOR
                const pad = size * 0.17;
                const gap = 5;
                const tile = (size - pad * 2 - gap) / 2;
                const vals = cell.bits || [0, 0, 0, 0];
                for (let i = 0; i < 4; i++) {
                    const row = Math.floor(i / 2);
                    const col = i % 2;
                    const tx = x + pad + col * (tile + gap);
                    const ty = y + pad + row * (tile + gap);
                    g.rect(tile, tile).move(tx, ty).radius(4)
                        .fill(vals[i] ? PALETTE.cyan : '#0b1222')
                        .stroke({ color: vals[i] ? '#67e8f9' : '#334155', width: 1.6 });
                }
                break;
            }
            case 'arrow_dot': {
                // Multi-rule Raven cell: arrow (left-center) + dot (right-center)
                drawArrow(g, cx - size * 0.14, cy, size * 0.44, cell.angle || 0, PALETTE.cyan);
                const dotFill = cell.dotFilled ? PALETTE.amber : 'none';
                g.circle(size * 0.2).center(cx + size * 0.22, cy)
                    .fill(dotFill).stroke({ color: PALETTE.amber, width: 2.6 });
                break;
            }
            case 'f_shape': {
                // Asymmetric F-shape with marker dot for rotation vs mirror Odd-One-Out
                const fg = g.group();
                const s = size * 0.28;
                // Vertical stem + top bar + mid bar
                fg.line(cx - s * 0.45, cy - s, cx - s * 0.45, cy + s).stroke({ color: PALETTE.cyan, width: 4.5, linecap: 'round' });
                fg.line(cx - s * 0.45, cy - s, cx + s * 0.75, cy - s).stroke({ color: PALETTE.cyan, width: 4.5, linecap: 'round' });
                fg.line(cx - s * 0.45, cy - s * 0.05, cx + s * 0.38, cy - s * 0.05).stroke({ color: PALETTE.cyan, width: 4.5, linecap: 'round' });
                fg.circle(10).center(cx + s * 0.75, cy - s).fill(PALETTE.amber);
                if (cell.mirror) {
                    fg.transform({ scaleX: -1, origin: [cx, cy] });
                }
                if (cell.angle) {
                    fg.rotate(cell.angle, cx, cy);
                }
                break;
            }
            case 'poly_dots': {
                // Outer regular polygon + inner countable dots
                const r = size * 0.34;
                const pts = regularPolygonPoints(cx, cy + (cell.sides === 3 ? 6 : 0), r, cell.sides, -90);
                g.polygon(pts).fill('rgba(34, 211, 238, 0.08)').stroke({ color: PALETTE.cyan, width: 2.5, linejoin: 'round' });
                const n = cell.dots || 3;
                const dotR = size * 0.11;
                const cyOff = cell.sides === 3 ? 6 : 0;
                if (n === 3) {
                    regularPolygonPoints(cx, cy + cyOff + 2, dotR, 3, -90).forEach(([dx, dy]) => g.circle(7).center(dx, dy).fill(PALETTE.amber));
                } else if (n === 4) {
                    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([sx, sy]) => g.circle(7).center(cx + sx * dotR * 0.85, cy + sy * dotR * 0.85).fill(PALETTE.amber));
                } else if (n === 5) {
                    regularPolygonPoints(cx, cy, dotR * 1.15, 5, -90).forEach(([dx, dy]) => g.circle(6.5).center(dx, dy).fill(PALETTE.amber));
                } else {
                    regularPolygonPoints(cx, cy, dotR * 1.2, n, -90).forEach(([dx, dy]) => g.circle(6.5).center(dx, dy).fill(PALETTE.amber));
                }
                break;
            }
            case 'iso_cube': {
                // Isometric 3D cube with Top, Left, Right face numbers
                const r = size * 0.36;
                const dx = r * Math.cos(Math.PI / 6);
                const dy = r * Math.sin(Math.PI / 6);
                const topPts = [[cx, cy - r], [cx + dx, cy - dy], [cx, cy], [cx - dx, cy - dy]];
                const leftPts = [[cx - dx, cy - dy], [cx, cy], [cx, cy + r], [cx - dx, cy + dy]];
                const rightPts = [[cx + dx, cy - dy], [cx, cy], [cx, cy + r], [cx + dx, cy + dy]];

                g.polygon(topPts).fill('#1e3a5f').stroke({ color: '#38bdf8', width: 1.8, linejoin: 'round' });
                g.polygon(leftPts).fill('#0f2540').stroke({ color: '#38bdf8', width: 1.8, linejoin: 'round' });
                g.polygon(rightPts).fill('#153052').stroke({ color: '#38bdf8', width: 1.8, linejoin: 'round' });

                const font = { family: 'JetBrains Mono, monospace', size: size * 0.19, weight: 800, anchor: 'middle' };
                g.text(String(cell.top)).font(font).fill('#f8fafc').center(cx, cy - r * 0.5);
                g.text(String(cell.left)).font(font).fill('#38bdf8').center(cx - dx * 0.5, cy + dy * 0.55);
                g.text(String(cell.right)).font(font).fill('#fbbf24').center(cx + dx * 0.5, cy + dy * 0.55);
                break;
            }
            case 'top_view_3x3': {
                // 3x3 orthographic top-down projection grid
                const pad = size * 0.16;
                const gap = 4;
                const tile = (size - pad * 2 - gap * 2) / 3;
                const grid = cell.grid || [];
                for (let r = 0; r < 3; r++) {
                    for (let c = 0; c < 3; c++) {
                        const on = grid[r] && grid[r][c];
                        g.rect(tile, tile).move(x + pad + c * (tile + gap), y + pad + r * (tile + gap)).radius(3)
                            .fill(on ? (on === 2 ? PALETTE.amber : PALETTE.cyan) : '#0b1222')
                            .stroke({ color: on ? '#e0f2fe' : '#334155', width: 1.4 });
                    }
                }
                break;
            }
        }
    }

    // Draw an unfolded cube net (cross shape)
    function drawCubeNet(container, spec) {
        const w = 340, h = 210;
        const draw = createCanvas(container, w, h);
        if (!draw) return;
        const s = 54, ox = 62, oy = 24;
        const faces = spec.faces || [
            { r: 0, c: 1, label: '1', fill: '#1e3a5f' },
            { r: 1, c: 0, label: '2', fill: '#0f2540' },
            { r: 1, c: 1, label: '3', fill: '#153052' },
            { r: 1, c: 2, label: '4', fill: '#0f2540' },
            { r: 1, c: 3, label: '5', fill: '#153052' },
            { r: 2, c: 1, label: '6', fill: '#1e3a5f' }
        ];
        faces.forEach((f) => {
            const x = ox + f.c * s;
            const y = oy + f.r * s;
            draw.rect(s, s).move(x, y).radius(4)
                .fill(f.fill || '#132642')
                .stroke({ color: '#38bdf8', width: 2 });
            draw.text(f.label).font({ family: 'JetBrains Mono, monospace', size: 22, weight: 800, anchor: 'middle' })
                .fill('#f8fafc').center(x + s / 2, y + s / 2);
        });
        draw.text('Gấp các mặt có số hướng ra ngoài').font({ family: 'Inter, sans-serif', size: 11, anchor: 'middle' })
            .fill('#94a3b8').center(w / 2, h - 10);
    }

    // Draw an isometric 3D block stack (list of [x, y, z] unit cubes)
    function drawIsoBlockStack(container, spec) {
        const w = 320, h = 230;
        const draw = createCanvas(container, w, h);
        if (!draw) return;

        const cubes = (spec.cubes || []).slice();
        // Painter's algorithm sort: back-to-front (x + y ascending, then z ascending)
        cubes.sort((a, b) => (a[0] + a[1] - (b[0] + b[1])) || (a[2] - b[2]));

        const u = 30; // unit edge
        const cos30 = Math.cos(Math.PI / 6);
        const sin30 = 0.5;
        const ox = 160;
        const oy = 96;

        function project(x, y, z) {
            return [
                ox + (x - y) * u * cos30,
                oy + (x + y) * u * sin30 - z * u
            ];
        }

        // Draw subtle 3x3 base floor grid first
        for (let r = 0; r < 3; r++) {
            for (let c = 0; c < 3; c++) {
                const p0 = project(c, r, 0);
                const p1 = project(c + 1, r, 0);
                const p2 = project(c + 1, r + 1, 0);
                const p3 = project(c, r + 1, 0);
                draw.polygon([p0, p1, p2, p3]).fill('rgba(30,41,59,0.45)').stroke({ color: '#334155', width: 1 });
            }
        }

        // Draw each unit cube
        cubes.forEach(([x, y, z]) => {
            const top = [project(x, y, z + 1), project(x + 1, y, z + 1), project(x + 1, y + 1, z + 1), project(x, y + 1, z + 1)];
            const left = [project(x, y + 1, z), project(x, y + 1, z + 1), project(x + 1, y + 1, z + 1), project(x + 1, y + 1, z)];
            const right = [project(x + 1, y, z), project(x + 1, y, z + 1), project(x + 1, y + 1, z + 1), project(x + 1, y + 1, z)];

            const isHigh = z >= 1;
            draw.polygon(left).fill(isHigh ? '#d97706' : '#0e7490').stroke({ color: '#082f49', width: 1.4, linejoin: 'round' });
            draw.polygon(right).fill(isHigh ? '#b45309' : '#155e75').stroke({ color: '#082f49', width: 1.4, linejoin: 'round' });
            draw.polygon(top).fill(isHigh ? '#fbbf24' : '#22d3ee').stroke({ color: '#e0f2fe', width: 1.4, linejoin: 'round' });
        });

        // Direction arrow indicating "Nhìn từ trên xuống" + "Phía trước"
        draw.text('↓ Nhìn từ trên xuống (Top View)').font({ family: 'Inter, sans-serif', size: 11, weight: 600, anchor: 'middle' })
            .fill('#94a3b8').center(w / 2, 16);
        draw.text('Phía trước ↘').font({ family: 'Inter, sans-serif', size: 10.5, anchor: 'middle' })
            .fill('#64748b').center(92, h - 14);
    }

    // Main render entry point for any visual spec
    function render(container, spec) {
        if (!container || !spec) return;

        if (spec.type === 'raven3x3') {
            const cellSize = 82, gap = 10, pad = 12;
            const total = cellSize * 3 + gap * 2 + pad * 2;
            const draw = createCanvas(container, total, total);
            if (!draw) return;
            const g = draw.group();
            for (let r = 0; r < 3; r++) {
                for (let c = 0; c < 3; c++) {
                    const idx = r * 3 + c;
                    drawCellContent(draw, g, spec.cells[idx], pad + c * (cellSize + gap), pad + r * (cellSize + gap), cellSize);
                }
            }
            return;
        }

        if (spec.type === 'sequence') {
            const n = spec.cells.length;
            const cellSize = 78, gap = 16, pad = 12;
            const w = n * cellSize + (n - 1) * gap + pad * 2;
            const h = cellSize + pad * 2;
            const draw = createCanvas(container, w, h);
            if (!draw) return;
            const g = draw.group();
            spec.cells.forEach((cell, i) => {
                const x = pad + i * (cellSize + gap);
                drawCellContent(draw, g, cell, x, pad, cellSize);
                if (i < n - 1) {
                    const ax = x + cellSize + gap / 2;
                    const ay = pad + cellSize / 2;
                    g.text('→').font({ family: 'Inter, sans-serif', size: 15, weight: 700, anchor: 'middle' })
                        .fill('#64748b').center(ax, ay);
                }
            });
            return;
        }

        if (spec.type === 'single') {
            const size = 92, pad = 6;
            const total = size + pad * 2;
            const draw = createCanvas(container, total, total);
            if (!draw) return;
            drawCellContent(draw, draw.group(), spec.cell, pad, pad, size);
            return;
        }

        if (spec.type === 'cube_net') {
            drawCubeNet(container, spec);
            return;
        }

        if (spec.type === 'iso_blocks') {
            drawIsoBlockStack(container, spec);
        }
    }

    window.LogicDraw = { render };
})();
