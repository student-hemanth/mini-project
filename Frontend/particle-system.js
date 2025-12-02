class ParticleSystem {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.particles = [];
        this.isRunning = false;
        this.animationId = null;
        
        // Configuration
        this.config = {
            particleCount: 150,
            particleSize: 2,
            connectionDistance: 120,
            mouseRadius: 100,
            particleSpeed: 0.5,
            colors: {
                particle: 'rgba(0, 212, 255, 0.8)',
                connection: 'rgba(0, 212, 255, 0.2)',
                mouseConnection: 'rgba(0, 212, 255, 0.4)'
            }
        };
        
        this.mouse = { x: 0, y: 0 };
        this.setupCanvas();
        this.createParticles();
        this.setupEventListeners();
    }

    setupCanvas() {
        this.resizeCanvas();
        
        // Set up high DPI support
        const dpr = window.devicePixelRatio || 1;
        const rect = this.canvas.getBoundingClientRect();
        
        this.canvas.width = rect.width * dpr;
        this.canvas.height = rect.height * dpr;
        this.canvas.style.width = rect.width + 'px';
        this.canvas.style.height = rect.height + 'px';
        
        this.ctx.scale(dpr, dpr);
        this.width = rect.width;
        this.height = rect.height;
    }

    resizeCanvas() {
        const parent = this.canvas.parentElement;
        if (parent) {
            this.canvas.style.width = '100%';
            this.canvas.style.height = '100%';
        }
    }

    setupEventListeners() {
        // Mouse movement
        this.canvas.addEventListener('mousemove', (e) => {
            const rect = this.canvas.getBoundingClientRect();
            this.mouse.x = e.clientX - rect.left;
            this.mouse.y = e.clientY - rect.top;
        });

        // Mouse leave
        this.canvas.addEventListener('mouseleave', () => {
            this.mouse.x = -1000;
            this.mouse.y = -1000;
        });

        // Handle resize
        window.addEventListener('resize', () => this.handleResize());
    }

    createParticles() {
        this.particles = [];
        
        for (let i = 0; i < this.config.particleCount; i++) {
            this.particles.push(new Particle(
                Math.random() * this.width,
                Math.random() * this.height,
                this.config.particleSpeed,
                this.config.particleSize
            ));
        }
    }

    start() {
        if (!this.isRunning) {
            this.isRunning = true;
            this.animate();
        }
    }

    stop() {
        if (this.isRunning) {
            this.isRunning = false;
            if (this.animationId) {
                cancelAnimationFrame(this.animationId);
                this.animationId = null;
            }
        }
    }

    animate() {
        if (!this.isRunning) return;

        this.update();
        this.draw();
        
        this.animationId = requestAnimationFrame(() => this.animate());
    }

    update() {
        // Update particles
        this.particles.forEach(particle => {
            particle.update(this.width, this.height);
            
            // Mouse interaction
            const dx = this.mouse.x - particle.x;
            const dy = this.mouse.y - particle.y;
            const distance = Math.sqrt(dx * dx + dy * dy);
            
            if (distance < this.config.mouseRadius) {
                const force = (this.config.mouseRadius - distance) / this.config.mouseRadius;
                const angle = Math.atan2(dy, dx);
                
                particle.vx -= Math.cos(angle) * force * 0.5;
                particle.vy -= Math.sin(angle) * force * 0.5;
            }
        });
    }

    draw() {
        // Clear canvas
        this.ctx.fillStyle = 'rgba(10, 15, 28, 0.1)';
        this.ctx.fillRect(0, 0, this.width, this.height);

        // Draw connections
        this.drawConnections();
        
        // Draw particles
        this.drawParticles();
    }

    drawConnections() {
        this.ctx.strokeStyle = this.config.colors.connection;
        this.ctx.lineWidth = 1;

        for (let i = 0; i < this.particles.length; i++) {
            for (let j = i + 1; j < this.particles.length; j++) {
                const dx = this.particles[i].x - this.particles[j].x;
                const dy = this.particles[i].y - this.particles[j].y;
                const distance = Math.sqrt(dx * dx + dy * dy);

                if (distance < this.config.connectionDistance) {
                    const opacity = (this.config.connectionDistance - distance) / this.config.connectionDistance;
                    this.ctx.globalAlpha = opacity * 0.5;
                    
                    this.ctx.beginPath();
                    this.ctx.moveTo(this.particles[i].x, this.particles[i].y);
                    this.ctx.lineTo(this.particles[j].x, this.particles[j].y);
                    this.ctx.stroke();
                }
            }

            // Mouse connections
            const dx = this.mouse.x - this.particles[i].x;
            const dy = this.mouse.y - this.particles[i].y;
            const distance = Math.sqrt(dx * dx + dy * dy);

            if (distance < this.config.mouseRadius) {
                const opacity = (this.config.mouseRadius - distance) / this.config.mouseRadius;
                this.ctx.globalAlpha = opacity;
                this.ctx.strokeStyle = this.config.colors.mouseConnection;
                
                this.ctx.beginPath();
                this.ctx.moveTo(this.particles[i].x, this.particles[i].y);
                this.ctx.lineTo(this.mouse.x, this.mouse.y);
                this.ctx.stroke();
            }
        }

        this.ctx.globalAlpha = 1;
    }

    drawParticles() {
        this.particles.forEach(particle => {
            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
            this.ctx.fillStyle = this.config.colors.particle;
            this.ctx.fill();
        });
    }

    handleResize() {
        this.setupCanvas();
        this.createParticles();
    }

    setTheme(isDark) {
        if (isDark) {
            this.config.colors = {
                particle: 'rgba(0, 212, 255, 0.8)',
                connection: 'rgba(0, 212, 255, 0.2)',
                mouseConnection: 'rgba(0, 212, 255, 0.4)'
            };
        } else {
            this.config.colors = {
                particle: 'rgba(0, 102, 204, 0.8)',
                connection: 'rgba(0, 102, 204, 0.2)',
                mouseConnection: 'rgba(0, 102, 204, 0.4)'
            };
        }
    }
}

class Particle {
    constructor(x, y, speed, size) {
        this.x = x;
        this.y = y;
        this.size = size;
        this.baseSize = size;
        
        // Random velocity
        const angle = Math.random() * Math.PI * 2;
        this.vx = Math.cos(angle) * speed * (Math.random() * 0.5 + 0.5);
        this.vy = Math.sin(angle) * speed * (Math.random() * 0.5 + 0.5);
        
        // Add some randomness to speed
        this.speed = speed * (Math.random() * 0.5 + 0.75);
        
        // Pulsing effect
        this.pulseOffset = Math.random() * Math.PI * 2;
        this.pulseSpeed = 0.02 + Math.random() * 0.02;
    }

    update(canvasWidth, canvasHeight) {
        // Update position
        this.x += this.vx;
        this.y += this.vy;

        // Bounce off walls
        if (this.x < 0 || this.x > canvasWidth) {
            this.vx *= -1;
            this.x = Math.max(0, Math.min(canvasWidth, this.x));
        }
        
        if (this.y < 0 || this.y > canvasHeight) {
            this.vy *= -1;
            this.y = Math.max(0, Math.min(canvasHeight, this.y));
        }

        // Add subtle pulsing effect
        this.pulseOffset += this.pulseSpeed;
        this.size = this.baseSize + Math.sin(this.pulseOffset) * 0.5;

        // Add slight drag
        this.vx *= 0.999;
        this.vy *= 0.999;

        // Maintain minimum speed
        const currentSpeed = Math.sqrt(this.vx * this.vx + this.vy * this.vy);
        if (currentSpeed < this.speed * 0.5) {
            const angle = Math.atan2(this.vy, this.vx);
            this.vx = Math.cos(angle) * this.speed * 0.7;
            this.vy = Math.sin(angle) * this.speed * 0.7;
        }
    }
}

// Advanced Particle System with 3D effects
class Advanced3DParticleSystem extends ParticleSystem {
    constructor(canvas) {
        super(canvas);
        this.camera = { x: 0, y: 0, z: 500 };
        this.focalLength = 300;
        this.particles3D = [];
        this.create3DParticles();
    }

    create3DParticles() {
        this.particles3D = [];
        
        for (let i = 0; i < this.config.particleCount; i++) {
            this.particles3D.push(new Particle3D(
                (Math.random() - 0.5) * 400,
                (Math.random() - 0.5) * 400,
                (Math.random() - 0.5) * 400,
                this.config.particleSpeed,
                this.config.particleSize
            ));
        }
    }

    update() {
        // Rotate the particle system
        const rotationSpeed = 0.005;
        const time = Date.now() * 0.001;
        
        this.particles3D.forEach(particle => {
            particle.update();
            
            // Apply rotation
            const cosY = Math.cos(time * rotationSpeed);
            const sinY = Math.sin(time * rotationSpeed);
            
            const x = particle.x * cosY - particle.z * sinY;
            const z = particle.x * sinY + particle.z * cosY;
            
            particle.rotatedX = x;
            particle.rotatedY = particle.y;
            particle.rotatedZ = z;
            
            // Project to 2D
            const distance = this.focalLength + particle.rotatedZ;
            particle.projectedX = (particle.rotatedX * this.focalLength) / distance + this.width / 2;
            particle.projectedY = (particle.rotatedY * this.focalLength) / distance + this.height / 2;
            particle.projectedSize = (particle.size * this.focalLength) / distance;
            
            // Calculate opacity based on z-depth
            particle.opacity = Math.max(0.1, Math.min(1, (distance - 200) / 600));
        });
    }

    drawParticles() {
        // Sort particles by z-depth for proper rendering
        const sortedParticles = [...this.particles3D].sort((a, b) => b.rotatedZ - a.rotatedZ);
        
        sortedParticles.forEach(particle => {
            if (particle.projectedX >= -50 && particle.projectedX <= this.width + 50 &&
                particle.projectedY >= -50 && particle.projectedY <= this.height + 50) {
                
                this.ctx.globalAlpha = particle.opacity;
                this.ctx.beginPath();
                this.ctx.arc(
                    particle.projectedX, 
                    particle.projectedY, 
                    Math.max(0.5, particle.projectedSize), 
                    0, Math.PI * 2
                );
                this.ctx.fillStyle = this.config.colors.particle;
                this.ctx.fill();
            }
        });
        
        this.ctx.globalAlpha = 1;
    }

    drawConnections() {
        const sortedParticles = [...this.particles3D].sort((a, b) => b.rotatedZ - a.rotatedZ);
        
        for (let i = 0; i < sortedParticles.length; i++) {
            for (let j = i + 1; j < sortedParticles.length; j++) {
                const particle1 = sortedParticles[i];
                const particle2 = sortedParticles[j];
                
                const dx = particle1.rotatedX - particle2.rotatedX;
                const dy = particle1.rotatedY - particle2.rotatedY;
                const dz = particle1.rotatedZ - particle2.rotatedZ;
                const distance = Math.sqrt(dx * dx + dy * dy + dz * dz);

                if (distance < this.config.connectionDistance) {
                    const opacity = (this.config.connectionDistance - distance) / this.config.connectionDistance;
                    const avgOpacity = (particle1.opacity + particle2.opacity) / 2;
                    
                    this.ctx.globalAlpha = opacity * avgOpacity * 0.3;
                    this.ctx.strokeStyle = this.config.colors.connection;
                    this.ctx.lineWidth = 1;
                    
                    this.ctx.beginPath();
                    this.ctx.moveTo(particle1.projectedX, particle1.projectedY);
                    this.ctx.lineTo(particle2.projectedX, particle2.projectedY);
                    this.ctx.stroke();
                }
            }
        }
        
        this.ctx.globalAlpha = 1;
    }

    handleResize() {
        this.setupCanvas();
        this.create3DParticles();
    }
}

class Particle3D {
    constructor(x, y, z, speed, size) {
        this.x = x;
        this.y = y;
        this.z = z;
        this.size = size;
        this.baseSize = size;
        
        // Random velocity in 3D space
        this.vx = (Math.random() - 0.5) * speed;
        this.vy = (Math.random() - 0.5) * speed;
        this.vz = (Math.random() - 0.5) * speed;
        
        this.speed = speed;
        this.rotatedX = x;
        this.rotatedY = y;
        this.rotatedZ = z;
        this.projectedX = 0;
        this.projectedY = 0;
        this.projectedSize = size;
        this.opacity = 1;
        
        // Pulsing effect
        this.pulseOffset = Math.random() * Math.PI * 2;
        this.pulseSpeed = 0.01 + Math.random() * 0.02;
    }

    update() {
        // Update position
        this.x += this.vx;
        this.y += this.vy;
        this.z += this.vz;

        // Bounce off boundaries
        const boundary = 200;
        if (Math.abs(this.x) > boundary) {
            this.vx *= -1;
            this.x = Math.sign(this.x) * boundary;
        }
        if (Math.abs(this.y) > boundary) {
            this.vy *= -1;
            this.y = Math.sign(this.y) * boundary;
        }
        if (Math.abs(this.z) > boundary) {
            this.vz *= -1;
            this.z = Math.sign(this.z) * boundary;
        }

        // Add pulsing effect
        this.pulseOffset += this.pulseSpeed;
        this.size = this.baseSize + Math.sin(this.pulseOffset) * 0.5;

        // Apply subtle drag
        this.vx *= 0.999;
        this.vy *= 0.999;
        this.vz *= 0.999;

        // Maintain minimum speed
        const currentSpeed = Math.sqrt(this.vx * this.vx + this.vy * this.vy + this.vz * this.vz);
        if (currentSpeed < this.speed * 0.3) {
            const factor = (this.speed * 0.5) / currentSpeed;
            this.vx *= factor;
            this.vy *= factor;
            this.vz *= factor;
        }
    }
}

// Export classes for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { ParticleSystem, Advanced3DParticleSystem };
}