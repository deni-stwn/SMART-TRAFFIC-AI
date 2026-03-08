/**
 * Smart Traffic AI — Intersection Canvas Simulator
 * Draws a realistic intersection with animated traffic lights and vehicles.
 */

class TrafficCanvasSimulator {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.W = canvas.width;
        this.H = canvas.height;
        this.CENTER = this.W / 2;

        // Road dimensions
        this.ROAD_WIDTH = 100;
        this.LANE_WIDTH = 50;
        this.HALF_ROAD = this.ROAD_WIDTH / 2;

        // State
        this.lights = { A: 'red', B: 'red', C: 'red', D: 'red' };
        this.vehicles = { A: 0, B: 0, C: 0, D: 0 };
        this.phase = 'A_C';
        this.greenTimeRemaining = 0;
        this.isYellow = false;
        this.isAllRed = false;

        // Vehicle objects for animation
        this.cars = { A: [], B: [], C: [], D: [] };

        // Animation
        this.lastTime = 0;
        this.spawnTimers = { A: 0, B: 0, C: 0, D: 0 };

        this._animate = this._animate.bind(this);
        requestAnimationFrame(this._animate);
    }

    updateState(data) {
        this.lights = data.lights || this.lights;
        this.vehicles = data.vehicles || this.vehicles;
        this.phase = data.phase || this.phase;
        this.greenTimeRemaining = data.green_time_remaining || 0;
        this.isYellow = data.is_yellow || false;
        this.isAllRed = data.is_all_red || false;

        // Ensure enough vehicles are spawned per direction
        for (const dir of ['A', 'B', 'C', 'D']) {
            const target = this.vehicles[dir] || 0;
            while (this.cars[dir].length < Math.min(target, 15)) {
                this._spawnCar(dir);
            }
            // Remove excess
            while (this.cars[dir].length > Math.max(target, 0)) {
                this.cars[dir].pop();
            }
        }
    }

    _spawnCar(dir) {
        const spread = () => Math.random() * 4 - 2; // lane jitter
        const offset = this.cars[dir].length * 35 + 60 + Math.random() * 15;

        let car;
        switch (dir) {
            case 'A': // Coming from top, going down
                car = { x: this.CENTER + this.LANE_WIDTH / 2 + spread(), y: this.CENTER - this.HALF_ROAD - offset, dir: 'A', speed: 1.5 + Math.random() * 0.5 };
                break;
            case 'C': // Coming from bottom, going up
                car = { x: this.CENTER - this.LANE_WIDTH / 2 + spread(), y: this.CENTER + this.HALF_ROAD + offset, dir: 'C', speed: 1.5 + Math.random() * 0.5 };
                break;
            case 'B': // Coming from left, going right
                car = { x: this.CENTER - this.HALF_ROAD - offset, y: this.CENTER + this.LANE_WIDTH / 2 + spread(), dir: 'B', speed: 1.5 + Math.random() * 0.5 };
                break;
            case 'D': // Coming from right, going left
                car = { x: this.CENTER + this.HALF_ROAD + offset, y: this.CENTER - this.LANE_WIDTH / 2 + spread(), dir: 'D', speed: 1.5 + Math.random() * 0.5 };
                break;
        }
        this.cars[dir].push(car);
    }

    _animate(timestamp) {
        const dt = timestamp - this.lastTime;
        this.lastTime = timestamp;

        this._update(dt);
        this._draw();

        requestAnimationFrame(this._animate);
    }

    _update(dt) {
        const stopLine = this.HALF_ROAD + 15;

        for (const dir of ['A', 'B', 'C', 'D']) {
            const isGreen = this.lights[dir] === 'green';
            const isYellow = this.lights[dir] === 'yellow';
            const canGo = isGreen;

            // Sort cars by distance to intersection for collision avoidance
            this.cars[dir].sort((a, b) => {
                switch (dir) {
                    case 'A': return b.y - a.y; // closest to center first
                    case 'C': return a.y - b.y;
                    case 'B': return b.x - a.x;
                    case 'D': return a.x - b.x;
                }
            });

            for (let i = 0; i < this.cars[dir].length; i++) {
                const car = this.cars[dir][i];
                let shouldStop = false;

                // Check if car should stop at red light
                if (!canGo) {
                    switch (dir) {
                        case 'A':
                            if (car.y + car.speed >= this.CENTER - stopLine && car.y < this.CENTER - stopLine + 5) shouldStop = true;
                            break;
                        case 'C':
                            if (car.y - car.speed <= this.CENTER + stopLine && car.y > this.CENTER + stopLine - 5) shouldStop = true;
                            break;
                        case 'B':
                            if (car.x + car.speed >= this.CENTER - stopLine && car.x < this.CENTER - stopLine + 5) shouldStop = true;
                            break;
                        case 'D':
                            if (car.x - car.speed <= this.CENTER + stopLine && car.x > this.CENTER + stopLine - 5) shouldStop = true;
                            break;
                    }
                }

                // Check collision with car ahead
                if (i > 0) {
                    const ahead = this.cars[dir][i - 1];
                    const dist = this._carDist(car, ahead, dir);
                    if (dist < 30) shouldStop = true;
                }

                if (!shouldStop) {
                    switch (dir) {
                        case 'A': car.y += car.speed; break;
                        case 'C': car.y -= car.speed; break;
                        case 'B': car.x += car.speed; break;
                        case 'D': car.x -= car.speed; break;
                    }
                }

                // Remove cars that passed through
                const margin = 80;
                let passed = false;
                switch (dir) {
                    case 'A': passed = car.y > this.H + margin; break; // Going down
                    case 'C': passed = car.y < -margin; break; // Going up
                    case 'B': passed = car.x > this.W + margin; break; // Going right
                    case 'D': passed = car.x < -margin; break; // Going left
                }

                if (passed) {
                    this.cars[dir].splice(i, 1);
                    i--;
                    // Respawn if needed
                    if (this.cars[dir].length < Math.min(this.vehicles[dir] || 0, 15)) {
                        this._spawnCar(dir);
                    }
                }
            }
        }
    }

    _carDist(a, b, dir) {
        switch (dir) {
            case 'A': return b.y - a.y;
            case 'C': return a.y - b.y;
            case 'B': return b.x - a.x;
            case 'D': return a.x - b.x;
        }
        return 999;
    }

    _draw() {
        const ctx = this.ctx;
        const W = this.W;
        const H = this.H;
        const C = this.CENTER;
        const RW = this.ROAD_WIDTH;
        const HR = this.HALF_ROAD;

        // ── Background ──
        ctx.fillStyle = '#1a2332';
        ctx.fillRect(0, 0, W, H);

        // ── Grass areas  ──
        ctx.fillStyle = '#1a3a2a';
        // Top-left
        ctx.fillRect(0, 0, C - HR, C - HR);
        // Top-right
        ctx.fillRect(C + HR, 0, W - C - HR, C - HR);
        // Bottom-left
        ctx.fillRect(0, C + HR, C - HR, H - C - HR);
        // Bottom-right
        ctx.fillRect(C + HR, C + HR, W - C - HR, H - C - HR);

        // ── Roads ──
        ctx.fillStyle = '#2d3748';
        // Vertical road
        ctx.fillRect(C - HR, 0, RW, H);
        // Horizontal road
        ctx.fillRect(0, C - HR, W, RW);
        // Intersection center
        ctx.fillRect(C - HR, C - HR, RW, RW);

        // ── Road markings ──
        ctx.setLineDash([15, 15]);
        ctx.strokeStyle = '#4a5568';
        ctx.lineWidth = 2;

        // Vertical center line (top)
        ctx.beginPath();
        ctx.moveTo(C, 0);
        ctx.lineTo(C, C - HR);
        ctx.stroke();
        // Vertical center line (bottom)
        ctx.beginPath();
        ctx.moveTo(C, C + HR);
        ctx.lineTo(C, H);
        ctx.stroke();
        // Horizontal center line (left)
        ctx.beginPath();
        ctx.moveTo(0, C);
        ctx.lineTo(C - HR, C);
        ctx.stroke();
        // Horizontal center line (right)
        ctx.beginPath();
        ctx.moveTo(C + HR, C);
        ctx.lineTo(W, C);
        ctx.stroke();

        ctx.setLineDash([]);

        // ── Stop lines ──
        ctx.strokeStyle = '#e2e8f0';
        ctx.lineWidth = 3;

        // A (top, stop before entering)
        ctx.beginPath();
        ctx.moveTo(C, C - HR - 5);
        ctx.lineTo(C + HR, C - HR - 5);
        ctx.stroke();
        // C (bottom)
        ctx.beginPath();
        ctx.moveTo(C - HR, C + HR + 5);
        ctx.lineTo(C, C + HR + 5);
        ctx.stroke();
        // B (left)
        ctx.beginPath();
        ctx.moveTo(C - HR - 5, C);
        ctx.lineTo(C - HR - 5, C + HR);
        ctx.stroke();
        // D (right)
        ctx.beginPath();
        ctx.moveTo(C + HR + 5, C - HR);
        ctx.lineTo(C + HR + 5, C);
        ctx.stroke();

        // ── Crosswalk patterns ──
        ctx.fillStyle = 'rgba(226,232,240,0.15)';
        for (let i = 0; i < 5; i++) {
            // Top crosswalk
            ctx.fillRect(C - HR + i * 20, C - HR - 15, 12, 10);
            // Bottom crosswalk
            ctx.fillRect(C - HR + i * 20, C + HR + 5, 12, 10);
            // Left crosswalk
            ctx.fillRect(C - HR - 15, C - HR + i * 20, 10, 12);
            // Right crosswalk
            ctx.fillRect(C + HR + 5, C - HR + i * 20, 10, 12);
        }

        // ── Traffic Lights ──
        this._drawTrafficLight(ctx, C + HR + 15, C - HR - 35, 'A');  // North
        this._drawTrafficLight(ctx, C - HR - 45, C + HR + 15, 'C');  // South
        this._drawTrafficLight(ctx, C - HR - 35, C - HR - 25, 'B');  // West
        this._drawTrafficLight(ctx, C + HR + 15, C + HR + 25, 'D');  // East

        // ── Vehicles ──
        for (const dir of ['A', 'B', 'C', 'D']) {
            for (const car of this.cars[dir]) {
                this._drawCar(ctx, car);
            }
        }

        // ── Direction Labels ──
        ctx.font = 'bold 14px Inter, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillStyle = '#94a3b8';
        ctx.fillText('A (North)', C, 20);
        ctx.fillText('C (South)', C, H - 10);

        ctx.save();
        ctx.translate(15, C);
        ctx.rotate(-Math.PI / 2);
        ctx.fillText('B (West)', 0, 0);
        ctx.restore();

        ctx.save();
        ctx.translate(W - 15, C);
        ctx.rotate(Math.PI / 2);
        ctx.fillText('D (East)', 0, 0);
        ctx.restore();

        // ── Vehicle count labels ──
        ctx.font = '12px Inter, sans-serif';
        ctx.fillStyle = '#22d3ee';
        ctx.fillText(`${this.vehicles.A || 0} vehicles`, C + HR + 50, C - HR - 50);
        ctx.fillStyle = '#a78bfa';
        ctx.fillText(`${this.vehicles.B || 0} vehicles`, C - HR - 60, C - HR - 40);
        ctx.fillStyle = '#fbbf24';
        ctx.fillText(`${this.vehicles.C || 0} vehicles`, C - HR - 60, C + HR + 50);
        ctx.fillStyle = '#fb7185';
        ctx.fillText(`${this.vehicles.D || 0} vehicles`, C + HR + 50, C + HR + 50);
    }

    _drawTrafficLight(ctx, x, y, direction) {
        const color = this.lights[direction] || 'red';

        // Housing
        ctx.fillStyle = '#1a1a2e';
        ctx.strokeStyle = '#2d3748';
        ctx.lineWidth = 2;
        this._roundRect(ctx, x, y, 28, 70, 6);

        const cx = x + 14;
        const colors = ['red', 'yellow', 'green'];
        const yPositions = [y + 14, y + 34, y + 54];
        const colorMap = {
            red: ['#ef4444', '#7f1d1d'],
            yellow: ['#eab308', '#713f12'],
            green: ['#22c55e', '#14532d'],
        };

        for (let i = 0; i < 3; i++) {
            const isActive = colors[i] === color;
            ctx.beginPath();
            ctx.arc(cx, yPositions[i], 8, 0, Math.PI * 2);
            ctx.fillStyle = isActive ? colorMap[colors[i]][0] : colorMap[colors[i]][1];
            ctx.fill();

            if (isActive) {
                ctx.shadowColor = colorMap[colors[i]][0];
                ctx.shadowBlur = 15;
                ctx.beginPath();
                ctx.arc(cx, yPositions[i], 8, 0, Math.PI * 2);
                ctx.fill();
                ctx.shadowBlur = 0;
            }
        }
    }

    _drawCar(ctx, car) {
        const carW = 18;
        const carH = 26;
        let w, h;

        // Car color based on direction
        const colors = { A: '#22d3ee', B: '#a78bfa', C: '#fbbf24', D: '#fb7185' };
        ctx.fillStyle = colors[car.dir] || '#ffffff';

        if (car.dir === 'A' || car.dir === 'C') {
            w = carW; h = carH;
        } else {
            w = carH; h = carW;
        }

        // Car body
        this._roundRect(ctx, car.x - w / 2, car.y - h / 2, w, h, 4);

        // Windshield
        ctx.fillStyle = 'rgba(0,0,0,0.3)';
        if (car.dir === 'A') {
            ctx.fillRect(car.x - w / 2 + 3, car.y - h / 2 + 3, w - 6, 7);
        } else if (car.dir === 'C') {
            ctx.fillRect(car.x - w / 2 + 3, car.y + h / 2 - 10, w - 6, 7);
        } else if (car.dir === 'B') {
            ctx.fillRect(car.x - w / 2 + 3, car.y - h / 2 + 3, 7, h - 6);
        } else {
            ctx.fillRect(car.x + w / 2 - 10, car.y - h / 2 + 3, 7, h - 6);
        }
    }

    _roundRect(ctx, x, y, w, h, r) {
        ctx.beginPath();
        ctx.moveTo(x + r, y);
        ctx.lineTo(x + w - r, y);
        ctx.quadraticCurveTo(x + w, y, x + w, y + r);
        ctx.lineTo(x + w, y + h - r);
        ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
        ctx.lineTo(x + r, y + h);
        ctx.quadraticCurveTo(x, y + h, x, y + h - r);
        ctx.lineTo(x, y + r);
        ctx.quadraticCurveTo(x, y, x + r, y);
        ctx.closePath();
        ctx.fill();
    }
}
