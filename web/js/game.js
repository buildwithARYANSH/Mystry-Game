/**
 * SQL Detective — 2D Campus Canvas Game Engine
 * Renders top-down research campus, animated characters, scanning camera vision cones,
 * interactive evidence objects, and player navigation.
 */

class CampusGame {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext("2d");

        // World dimensions
        this.worldWidth = CAMPUS_MAP.width;
        this.worldHeight = CAMPUS_MAP.height;

        // Player state
        this.player = {
            x: 420,
            y: 220,
            radius: 14,
            speed: 3.6,
            vx: 0,
            vy: 0,
            facing: "down", // "up", "down", "left", "right"
            walkFrame: 0,
            isMoving: false
        };

        // Camera viewport
        this.camera = {
            x: 0,
            y: 0,
            scale: 1.0
        };

        // Input tracking
        this.keys = {};
        this.mouse = { x: 0, y: 0, worldX: 0, worldY: 0, isDown: false };
        this.targetPoint = null; // Click-to-move target

        // Active interaction focus
        this.activeTarget = null; // Evidence or NPC currently in range

        // Camera animation timers
        this.time = 0;

        // NPCs cloned from mapData
        this.npcs = CAMPUS_MAP.npcs.map(npc => ({
            ...npc,
            startX: npc.x,
            startY: npc.y,
            angle: Math.random() * Math.PI * 2,
            targetX: npc.x,
            targetY: npc.y,
            changeTimer: 0
        }));

        this.initEvents();
        this.resize();
        window.addEventListener("resize", () => this.resize());
    }

    resize() {
        const rect = this.canvas.parentElement.getBoundingClientRect();
        this.canvas.width = rect.width;
        this.canvas.height = rect.height;
    }

    initEvents() {
        window.addEventListener("keydown", (e) => {
            const key = e.key.toLowerCase();
            this.keys[key] = true;

            // Initialize audio on first user gesture
            sounds.init();

            // Handle Interaction key 'E' or Space
            if ((key === "e" || key === " ") && this.activeTarget) {
                e.preventDefault();
                this.triggerInteraction(this.activeTarget);
            }
        });

        window.addEventListener("keyup", (e) => {
            const key = e.key.toLowerCase();
            this.keys[key] = false;
        });

        // Click on canvas to move or interact
        this.canvas.addEventListener("mousedown", (e) => {
            sounds.init();
            const rect = this.canvas.getBoundingClientRect();
            this.mouse.x = e.clientX - rect.left;
            this.mouse.y = e.clientY - rect.top;
            this.mouse.worldX = this.mouse.x + this.camera.x;
            this.mouse.worldY = this.mouse.y + this.camera.y;

            // Check if clicked directly on an interactable object
            const clickedObject = this.findNearbyInteractable(this.mouse.worldX, this.mouse.worldY, 35);
            if (clickedObject) {
                this.targetPoint = { x: clickedObject.x, y: clickedObject.y };
            } else {
                this.targetPoint = { x: this.mouse.worldX, y: this.mouse.worldY };
            }
        });
    }

    update() {
        this.time += 0.03;

        // Player input movement
        let dx = 0;
        let dy = 0;

        if (this.keys["w"] || this.keys["arrowup"]) { dy -= 1; this.player.facing = "up"; }
        if (this.keys["s"] || this.keys["arrowdown"]) { dy += 1; this.player.facing = "down"; }
        if (this.keys["a"] || this.keys["arrowleft"]) { dx -= 1; this.player.facing = "left"; }
        if (this.keys["d"] || this.keys["arrowright"]) { dx += 1; this.player.facing = "right"; }

        if (dx !== 0 || dy !== 0) {
            this.targetPoint = null; // Keyboard cancels click-to-move
            // Normalize
            const len = Math.hypot(dx, dy);
            this.player.vx = (dx / len) * this.player.speed;
            this.player.vy = (dy / len) * this.player.speed;
            this.player.isMoving = true;
        } else if (this.targetPoint) {
            // Click-to-move navigation
            const dist = Math.hypot(this.targetPoint.x - this.player.x, this.targetPoint.y - this.player.y);
            if (dist > 6) {
                this.player.vx = ((this.targetPoint.x - this.player.x) / dist) * this.player.speed;
                this.player.vy = ((this.targetPoint.y - this.player.y) / dist) * this.player.speed;
                this.player.isMoving = true;

                if (Math.abs(this.player.vx) > Math.abs(this.player.vy)) {
                    this.player.facing = this.player.vx > 0 ? "right" : "left";
                } else {
                    this.player.facing = this.player.vy > 0 ? "down" : "up";
                }
            } else {
                this.player.vx = 0;
                this.player.vy = 0;
                this.player.isMoving = false;
                this.targetPoint = null;
            }
        } else {
            this.player.vx = 0;
            this.player.vy = 0;
            this.player.isMoving = false;
        }

        // Apply movement with boundary clamps
        this.player.x += this.player.vx;
        this.player.y += this.player.vy;

        // Keep inside campus map
        this.player.x = Math.max(50, Math.min(this.worldWidth - 50, this.player.x));
        this.player.y = Math.max(60, Math.min(this.worldHeight - 60, this.player.y));

        if (this.player.isMoving) {
            this.player.walkFrame += 0.2;
            if (Math.floor(this.player.walkFrame) % 12 === 0) {
                sounds.playFootstep();
            }
        }

        // Update NPCs roaming
        this.updateNPCs();

        // Check for interactable within proximity
        this.activeTarget = this.findNearbyInteractable(this.player.x, this.player.y, 50);

        // Update camera position to follow player smoothly
        const targetCamX = this.player.x - this.canvas.width / 2;
        const targetCamY = this.player.y - this.canvas.height / 2;

        const maxCamX = Math.max(0, this.worldWidth - this.canvas.width);
        const maxCamY = Math.max(0, this.worldHeight - this.canvas.height);

        this.camera.x += (Math.max(0, Math.min(maxCamX, targetCamX)) - this.camera.x) * 0.1;
        this.camera.y += (Math.max(0, Math.min(maxCamY, targetCamY)) - this.camera.y) * 0.1;
    }

    updateNPCs() {
        this.npcs.forEach(npc => {
            if (npc.speed <= 0) return;

            npc.changeTimer += 0.02;
            if (npc.changeTimer > 3) {
                npc.changeTimer = 0;
                const angle = Math.random() * Math.PI * 2;
                const dist = Math.random() * (npc.patrolRadius || 40);
                npc.targetX = npc.startX + Math.cos(angle) * dist;
                npc.targetY = npc.startY + Math.sin(angle) * dist;
            }

            const dist = Math.hypot(npc.targetX - npc.x, npc.targetY - npc.y);
            if (dist > 3) {
                npc.x += ((npc.targetX - npc.x) / dist) * npc.speed;
                npc.y += ((npc.targetY - npc.y) / dist) * npc.speed;
            }
        });
    }

    findNearbyInteractable(x, y, maxDist = 50) {
        // Check evidence objects
        for (const ev of CAMPUS_MAP.evidenceObjects) {
            const dist = Math.hypot(ev.x - x, ev.y - y);
            if (dist <= maxDist) {
                return { ...ev, category: "evidence", distance: dist };
            }
        }

        // Check NPCs
        for (const npc of this.npcs) {
            const dist = Math.hypot(npc.x - x, npc.y - y);
            if (dist <= maxDist) {
                return { ...npc, category: "npc", distance: dist };
            }
        }

        return null;
    }

    triggerInteraction(target) {
        sounds.playInteract();
        if (target.category === "evidence") {
            window.dialogueSystem.showEvidence(target);
        } else if (target.category === "npc") {
            window.dialogueSystem.showNPC(target);
        }
    }

    teleportToRoom(roomNumber) {
        const room = CAMPUS_MAP.rooms.find(r => r.number.toLowerCase() === roomNumber.toLowerCase());
        if (room) {
            this.player.x = room.x + room.width / 2;
            this.player.y = room.y + room.height / 2;
            this.targetPoint = null;
            sounds.playInteract();
        }
    }

    render() {
        const ctx = this.ctx;
        ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        ctx.save();
        // Translate world to camera view
        ctx.translate(-Math.round(this.camera.x), -Math.round(this.camera.y));

        // 1. Draw Campus Background & Grid
        this.drawBackground(ctx);

        // 2. Draw Buildings & Labeled Rooms
        this.drawBuildingsAndRooms(ctx);

        // 3. Draw CCTV Camera Vision Cones
        this.drawCameraVisionCones(ctx);

        // 4. Draw Interactive Evidence Objects
        this.drawEvidenceObjects(ctx);

        // 5. Draw NPCs
        this.drawNPCs(ctx);

        // 6. Draw Player Detective
        this.drawPlayer(ctx);

        // 7. Draw Interaction Prompt if near object
        if (this.activeTarget) {
            this.drawInteractionPrompt(ctx, this.activeTarget);
        }

        ctx.restore();

        // 8. Draw HUD overlays (Mini-map, Case Title, Controls Legend)
        this.drawHUD(ctx);
    }

    drawBackground(ctx) {
        // Deep cyber slate background
        ctx.fillStyle = "#070a12";
        ctx.fillRect(0, 0, this.worldWidth, this.worldHeight);

        // Subtle grid lines
        ctx.strokeStyle = "rgba(0, 210, 255, 0.035)";
        ctx.lineWidth = 1;
        const gridStep = 40;

        for (let x = 0; x <= this.worldWidth; x += gridStep) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, this.worldHeight);
            ctx.stroke();
        }

        for (let y = 0; y <= this.worldHeight; y += gridStep) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(this.worldWidth, y);
            ctx.stroke();
        }

        // Draw Road / Gate Area at bottom
        ctx.fillStyle = "#0c1017";
        ctx.fillRect(40, 610, 1320, 240);

        // Road dashed line
        ctx.strokeStyle = "rgba(255, 215, 0, 0.25)";
        ctx.lineWidth = 3;
        ctx.setLineDash([20, 15]);
        ctx.beginPath();
        ctx.moveTo(60, 730);
        ctx.lineTo(1340, 730);
        ctx.stroke();
        ctx.setLineDash([]);
    }

    drawBuildingsAndRooms(ctx) {
        // Draw Building outer boundaries
        CAMPUS_MAP.buildings.forEach(bld => {
            ctx.fillStyle = bld.color;
            ctx.strokeStyle = bld.borderColor;
            ctx.lineWidth = 2;
            this.roundRect(ctx, bld.x, bld.y, bld.width, bld.height, 12, true, true);

            // Building Banner header
            ctx.fillStyle = "rgba(0, 0, 0, 0.55)";
            ctx.fillRect(bld.x + 2, bld.y + 2, bld.width - 4, 28);

            ctx.save();
            ctx.fillStyle = bld.borderColor;
            ctx.font = "bold 12px 'Orbitron', monospace";
            ctx.textAlign = "left";
            ctx.textBaseline = "middle";
            ctx.fillText(bld.name, bld.x + 14, bld.y + 16);

            const nameW = ctx.measureText(bld.name).width;
            ctx.font = "10px monospace";
            const badgeW = ctx.measureText(bld.badge).width;
            if (bld.width > nameW + badgeW + 50) {
                ctx.fillStyle = "#94a3b8";
                ctx.textAlign = "right";
                ctx.fillText(bld.badge, bld.x + bld.width - 16, bld.y + 16);
            }
            ctx.restore();
        });

        // Draw Specific Rooms
        CAMPUS_MAP.rooms.forEach(room => {
            // Room floor
            ctx.fillStyle = room.color;
            ctx.strokeStyle = room.borderColor;
            ctx.lineWidth = room.isCrimeScene ? 2.5 : 1.5;

            // Clean, steady room border
            ctx.shadowBlur = 0;
            this.roundRect(ctx, room.x, room.y, room.width, room.height, 8, true, true);

            // Room Title Bar
            ctx.fillStyle = "rgba(0, 0, 0, 0.65)";
            ctx.fillRect(room.x + 1, room.y + 1, room.width - 2, 26);

            ctx.save();
            // Calculate dynamic text width so room.name starts AFTER room.number
            ctx.font = "bold 12px 'Orbitron', monospace";
            ctx.fillStyle = room.borderColor;
            ctx.textAlign = "left";
            ctx.textBaseline = "middle";
            ctx.fillText(room.number, room.x + 10, room.y + 14);
            const numWidth = ctx.measureText(room.number).width;

            // Separator dot
            ctx.fillStyle = "rgba(255, 255, 255, 0.35)";
            ctx.font = "12px monospace";
            ctx.fillText("•", room.x + 10 + numWidth + 6, room.y + 14);

            // Room name
            ctx.fillStyle = "#e2e8f0";
            ctx.font = "bold 11px 'Segoe UI', sans-serif";
            ctx.fillText(room.name, room.x + 10 + numWidth + 18, room.y + 14);

            // Subtitle / Security level badge
            ctx.fillStyle = room.isCrimeScene ? "#ff2a55" : "#64748b";
            ctx.font = "10px monospace";
            ctx.fillText(room.subtitle, room.x + 10, room.y + 40);
            ctx.restore();

            // Draw Crime Scene Tape on LAB-302
            if (room.isCrimeScene) {
                this.drawPoliceTape(ctx, room.x, room.y + room.height - 25, room.width);
            }

            // Draw Room Props (No doors drawn)
            this.drawRoomProps(ctx, room);
        });
    }

    drawRoomProps(ctx, room) {
        if (room.number === "LAB-302") {
            // Quantum Containment Cradle
            const cx = room.x + 160;
            const cy = room.y + 115;

            ctx.strokeStyle = "#ff2a55";
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.arc(cx, cy, 32, 0, Math.PI * 2);
            ctx.stroke();

            // Broken quantum rings
            ctx.strokeStyle = "rgba(255, 42, 85, 0.4)";
            ctx.beginPath();
            ctx.arc(cx, cy, 22, 0, Math.PI * 1.5);
            ctx.stroke();

            ctx.fillStyle = "rgba(255, 42, 85, 0.15)";
            ctx.beginPath();
            ctx.arc(cx, cy, 14, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#ff2a55";
            ctx.font = "bold 10px monospace";
            ctx.fillText("EMPTY CRADLE", cx - 40, cy + 50);
        } else if (room.number === "STR-105") {
            // Component Racks
            ctx.fillStyle = "#2d281a";
            ctx.fillRect(room.x + 30, room.y + 80, 50, 90);
            ctx.fillRect(room.x + 240, room.y + 80, 50, 90);

            // HVAC Vent Duct on ceiling
            ctx.strokeStyle = "#eab308";
            ctx.lineWidth = 1.5;
            ctx.strokeRect(room.x + 150, room.y + 70, 45, 30);
            ctx.fillStyle = "rgba(234, 179, 8, 0.15)";
            ctx.fillRect(room.x + 150, room.y + 70, 45, 30);
        } else if (room.number === "SRV-401") {
            // Server stacks with calm, steady status lights
            for (let i = 0; i < 4; i++) {
                const sx = room.x + 40 + i * 70;
                const sy = room.y + 80;
                ctx.fillStyle = "#0f232d";
                ctx.fillRect(sx, sy, 45, 90);
                ctx.strokeStyle = "#10b981";
                ctx.lineWidth = 1;
                ctx.strokeRect(sx, sy, 45, 90);

                // Steady status LEDs (no flickering)
                for (let r = 0; r < 5; r++) {
                    const isGreen = (r % 2 === 0);
                    ctx.fillStyle = isGreen ? "#10b981" : "#065f46";
                    ctx.fillRect(sx + 8, sy + 15 + r * 14, 5, 4);

                    const isBlue = ((r + i) % 2 === 1);
                    ctx.fillStyle = isBlue ? "#38bdf8" : "#075985";
                    ctx.fillRect(sx + 28, sy + 15 + r * 14, 5, 4);
                }
            }
        } else if (room.number === "SEC-201") {
            // Surveillance Wall with 6 CCTV monitors
            for (let m = 0; m < 6; m++) {
                const mx = room.x + 40 + (m % 3) * 115;
                const my = room.y + 65 + Math.floor(m / 3) * 55;
                ctx.fillStyle = "#0c1524";
                ctx.fillRect(mx, my, 100, 42);
                ctx.strokeStyle = "#38bdf8";
                ctx.lineWidth = 1;
                ctx.strokeRect(mx, my, 100, 42);

                ctx.fillStyle = "#38bdf8";
                ctx.font = "8px monospace";
                ctx.fillText(`CAM-0${m + 1}`, mx + 6, my + 14);

                // Camera static or signal line
                if (m === 3) {
                    // CAM-04 (Storage) is degraded!
                    ctx.fillStyle = "#ff2a55";
                    ctx.fillText("LOST SIGNAL", mx + 20, my + 28);
                } else {
                    ctx.fillStyle = "rgba(56, 189, 248, 0.4)";
                    ctx.fillRect(mx + 6, my + 22, 85, 8);
                }
            }
        } else if (room.number === "LCK-101") {
            // Locker bank
            for (let k = 0; k < 6; k++) {
                const lx = room.x + 40 + k * 60;
                const ly = room.y + 75;
                const isB04 = (k === 3);

                ctx.fillStyle = isB04 ? "#3b1e33" : "#1a162b";
                ctx.strokeStyle = isB04 ? "#ff2a55" : "#a855f7";
                ctx.lineWidth = isB04 ? 2 : 1;
                ctx.fillRect(lx, ly, 45, 95);
                ctx.strokeRect(lx, ly, 45, 95);

                ctx.fillStyle = isB04 ? "#ff2a55" : "#c084fc";
                ctx.font = "bold 9px monospace";
                ctx.fillText(isB04 ? "B-04" : `A-0${k + 1}`, lx + 10, ly + 22);

                if (isB04) {
                    ctx.fillStyle = "#ffd600";
                    ctx.font = "bold 9px monospace";
                    ctx.fillText("EVID #1", lx + 6, ly + 85);
                }
            }
        }
    }

    drawPoliceTape(ctx, x, y, width) {
        ctx.save();
        ctx.fillStyle = "#ffd600";
        ctx.fillRect(x, y, width, 14);

        ctx.fillStyle = "#000000";
        ctx.font = "bold 9px 'Orbitron', monospace";
        for (let tx = x + 10; tx < x + width - 80; tx += 120) {
            ctx.fillText("POLICE LINE • DO NOT CROSS", tx, y + 10);
        }
        ctx.restore();
    }

    drawCameraVisionCones(ctx) {
        CAMPUS_MAP.rooms.forEach(room => {
            if (!room.camera) return;
            const cam = room.camera;

            // Calm, steady surveillance coverage zone (no erratic sweeping)
            const currentAngle = (cam.angle * Math.PI) / 180;
            const range = 95;
            const spread = (cam.fov * Math.PI) / 180;

            const isDegraded = cam.status === "DEGRADED";
            const coneColor = isDegraded ? "244, 63, 94" : "56, 189, 248";
            const baseAlpha = isDegraded ? 0.08 : 0.05;

            // Soft ambient coverage cone
            const grad = ctx.createRadialGradient(cam.x, cam.y, 8, cam.x, cam.y, range);
            grad.addColorStop(0, `rgba(${coneColor}, ${baseAlpha})`);
            grad.addColorStop(1, `rgba(${coneColor}, 0)`);

            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.moveTo(cam.x, cam.y);
            ctx.arc(cam.x, cam.y, range, currentAngle - spread / 2, currentAngle + spread / 2);
            ctx.closePath();
            ctx.fill();

            // Camera physical housing
            ctx.fillStyle = "#0f172a";
            ctx.strokeStyle = isDegraded ? "#f43f5e" : "#38bdf8";
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.arc(cam.x, cam.y, 6, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();

            // Calm, steady status LED (no rapid strobe)
            ctx.fillStyle = isDegraded ? "#f43f5e" : "#10b981";
            ctx.beginPath();
            ctx.arc(cam.x, cam.y, 2, 0, Math.PI * 2);
            ctx.fill();
        });
    }

    drawEvidenceObjects(ctx) {
        CAMPUS_MAP.evidenceObjects.forEach(ev => {
            const isFocused = (this.activeTarget && this.activeTarget.id === ev.id);

            // Calm, steady marker ring (highlights gently only when player is near)
            ctx.strokeStyle = isFocused ? "rgba(245, 158, 11, 0.8)" : "rgba(245, 158, 11, 0.25)";
            ctx.lineWidth = isFocused ? 2 : 1;
            ctx.beginPath();
            ctx.arc(ev.x, ev.y, isFocused ? 18 : 15, 0, Math.PI * 2);
            ctx.stroke();

            // Center jewel icon
            ctx.fillStyle = "#f59e0b";
            ctx.beginPath();
            ctx.arc(ev.x, ev.y, 11, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#000000";
            ctx.font = "12px sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(ev.icon || "🔍", ev.x, ev.y);

            // Label beneath object with sleek dark pill backdrop
            const label = ev.name;
            ctx.font = "bold 10px monospace";
            const lblWidth = ctx.measureText(label).width;

            ctx.fillStyle = "rgba(6, 10, 18, 0.9)";
            ctx.strokeStyle = "rgba(255, 183, 0, 0.4)";
            ctx.lineWidth = 1;
            this.roundRect(ctx, ev.x - lblWidth / 2 - 5, ev.y + 14, lblWidth + 10, 16, 3, true, true);

            ctx.fillStyle = "#ffd600";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(label, ev.x, ev.y + 22);

            ctx.textAlign = "start";
            ctx.textBaseline = "alphabetic";
        });
    }

    drawNPCs(ctx) {
        this.npcs.forEach(npc => {
            // Shadow
            ctx.fillStyle = "rgba(0, 0, 0, 0.4)";
            ctx.beginPath();
            ctx.ellipse(npc.x, npc.y + 12, 12, 6, 0, 0, Math.PI * 2);
            ctx.fill();

            // NPC Body
            ctx.fillStyle = npc.color;
            ctx.beginPath();
            ctx.arc(npc.x, npc.y, 13, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#ffffff";
            ctx.lineWidth = 1.5;
            ctx.stroke();

            // Avatar icon
            ctx.font = "13px sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(npc.avatarIcon || "👤", npc.x, npc.y);

            // Compact Name Pill above character
            ctx.font = "bold 10px 'Segoe UI', sans-serif";
            const nameW = ctx.measureText(npc.name).width;

            ctx.fillStyle = "rgba(6, 10, 18, 0.9)";
            ctx.strokeStyle = npc.color;
            ctx.lineWidth = 1;
            this.roundRect(ctx, npc.x - nameW / 2 - 5, npc.y - 27, nameW + 10, 15, 3, true, true);

            ctx.fillStyle = "#ffffff";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(npc.name, npc.x, npc.y - 19);

            ctx.textAlign = "start";
            ctx.textBaseline = "alphabetic";
        });
    }

    drawPlayer(ctx) {
        const p = this.player;

        // Flashlight beam projecting in front of detective
        ctx.save();
        let beamAngle = 0;
        if (p.facing === "up") beamAngle = -Math.PI / 2;
        else if (p.facing === "down") beamAngle = Math.PI / 2;
        else if (p.facing === "left") beamAngle = Math.PI;
        else if (p.facing === "right") beamAngle = 0;

        const beamDist = 130;
        const beamFov = Math.PI * 0.45;
        const beamGrad = ctx.createRadialGradient(p.x, p.y, 10, p.x, p.y, beamDist);
        beamGrad.addColorStop(0, "rgba(56, 189, 248, 0.12)");
        beamGrad.addColorStop(1, "rgba(56, 189, 248, 0)");

        ctx.fillStyle = beamGrad;
        ctx.beginPath();
        ctx.moveTo(p.x, p.y);
        ctx.arc(p.x, p.y, beamDist, beamAngle - beamFov / 2, beamAngle + beamFov / 2);
        ctx.closePath();
        ctx.fill();
        ctx.restore();

        // Player shadow
        ctx.fillStyle = "rgba(0, 0, 0, 0.45)";
        ctx.beginPath();
        ctx.ellipse(p.x, p.y + 14, 14, 7, 0, 0, Math.PI * 2);
        ctx.fill();

        // Detective Body (Cyan Fedora & Coat)
        ctx.fillStyle = "#00e5ff";
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 2;
        ctx.stroke();

        // Detective icon
        ctx.font = "14px sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("🕵️", p.x, p.y);

        // Detective Name Tag (beneath player to avoid collision with prompts)
        ctx.font = "bold 10px 'Orbitron', monospace";
        const detLabel = "LEAD DETECTIVE";
        const detW = ctx.measureText(detLabel).width;

        ctx.fillStyle = "rgba(6, 10, 18, 0.9)";
        ctx.strokeStyle = "#00f0ff";
        ctx.lineWidth = 1;
        this.roundRect(ctx, p.x - detW / 2 - 5, p.y + 16, detW + 10, 15, 3, true, true);

        ctx.fillStyle = "#00e5ff";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(detLabel, p.x, p.y + 24);

        ctx.textAlign = "start";
        ctx.textBaseline = "alphabetic";
    }

    drawInteractionPrompt(ctx, target) {
        const px = target.x;
        const py = target.y - 36;

        ctx.save();
        const label = target.category === "npc" ? `[E] INTERROGATE ${target.name.toUpperCase()}` : `[E] INVESTIGATE: ${target.name.toUpperCase()}`;

        ctx.font = "bold 11px 'Orbitron', monospace";
        const width = ctx.measureText(label).width + 24;

        // Glowing background badge
        ctx.fillStyle = "rgba(10, 15, 26, 0.9)";
        ctx.strokeStyle = "#ffd600";
        ctx.lineWidth = 1.5;
        this.roundRect(ctx, px - width / 2, py - 14, width, 26, 6, true, true);

        ctx.fillStyle = "#ffd600";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(label, px, py - 1);
        ctx.restore();
    }

    drawHUD(ctx) {
        // 1. Controls HUD Panel in lower-left (styled like reference screenshot!)
        const hudX = 20;
        const hudY = this.canvas.height - 110;

        ctx.save();
        ctx.fillStyle = "rgba(10, 16, 28, 0.85)";
        ctx.strokeStyle = "#00f0ff";
        ctx.lineWidth = 1.5;
        this.roundRect(ctx, hudX, hudY, 180, 90, 8, true, true);

        // Detective mini portrait
        ctx.font = "24px sans-serif";
        ctx.fillText("🕵️", hudX + 16, hudY + 45);

        // Keys diagram
        ctx.fillStyle = "#e2e8f0";
        ctx.font = "bold 11px monospace";
        ctx.fillText("CONTROLS", hudX + 55, hudY + 22);

        this.drawKeyButton(ctx, hudX + 85, hudY + 35, "W");
        this.drawKeyButton(ctx, hudX + 60, hudY + 58, "A");
        this.drawKeyButton(ctx, hudX + 85, hudY + 58, "S");
        this.drawKeyButton(ctx, hudX + 110, hudY + 58, "D");
        this.drawKeyButton(ctx, hudX + 145, hudY + 46, "E", "#ffd600");

        // 2. Case Level Banner in top-left (styled like reference screenshot Level 1 banner!)
        const banX = 20;
        const banY = 20;
        ctx.fillStyle = "rgba(13, 20, 36, 0.9)";
        ctx.strokeStyle = "#ffb700";
        ctx.lineWidth = 2;
        this.roundRect(ctx, banX, banY, 260, 50, 8, true, true);

        ctx.fillStyle = "#ffd600";
        ctx.font = "bold 14px 'Orbitron', monospace";
        ctx.fillText("CASE #047: NIGHTFALL", banX + 16, banY + 23);

        ctx.fillStyle = "#94a3b8";
        ctx.font = "11px monospace";
        ctx.fillText("LOC: LAB-302 • TIME: 23:47", banX + 16, banY + 40);

        ctx.restore();
    }

    drawKeyButton(ctx, x, y, key, color = "#00f0ff") {
        ctx.fillStyle = "rgba(0, 0, 0, 0.6)";
        ctx.strokeStyle = color;
        ctx.lineWidth = 1;
        this.roundRect(ctx, x, y, 20, 20, 4, true, true);

        ctx.fillStyle = color;
        ctx.font = "bold 10px monospace";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(key, x + 10, y + 10);
        ctx.textAlign = "start";
        ctx.textBaseline = "alphabetic";
    }

    roundRect(ctx, x, y, width, height, radius, fill, stroke) {
        ctx.beginPath();
        ctx.moveTo(x + radius, y);
        ctx.lineTo(x + width - radius, y);
        ctx.quadraticCurveTo(x + width, y, x + width, y + radius);
        ctx.lineTo(x + width, y + height - radius);
        ctx.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
        ctx.lineTo(x + radius, y + height);
        ctx.quadraticCurveTo(x, y + height, x, y + height - radius);
        ctx.lineTo(x, y + radius);
        ctx.quadraticCurveTo(x, y, x + radius, y);
        ctx.closePath();
        if (fill) ctx.fill();
        if (stroke) ctx.stroke();
    }
}

function led22On(on) {
    return on ? "#38bdf8" : "#0c2838";
}
