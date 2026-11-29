/**
 * SQL Detective — Accusation Interrogation, Crime Reconstruction & Certificate
 * Evaluates player findings against database constraints and generates case closure verdict.
 */

class AccusationManager {
    constructor() {
        this.modal = document.getElementById("accusationModal");
        this.form = document.getElementById("accusationForm");
        this.resultContainer = document.getElementById("accusationResult");
        this.closeBtn = document.getElementById("accusationCloseBtn");

        this.initEvents();
    }

    initEvents() {
        if (this.closeBtn) {
            this.closeBtn.addEventListener("click", () => this.hide());
        }

        if (this.form) {
            this.form.addEventListener("submit", (e) => {
                e.preventDefault();
                this.submitAccusation();
            });
        }
    }

    show() {
        sounds.playAlert();
        if (this.modal) {
            this.modal.classList.remove("hidden");
            this.form.classList.remove("hidden");
            this.resultContainer.classList.add("hidden");
            this.resultContainer.innerHTML = "";
        }
    }

    hide() {
        if (this.modal) {
            this.modal.classList.add("hidden");
        }
    }

    async submitAccusation() {
        const formData = new FormData(this.form);
        const payload = {
            ans1: formData.get("ans1"),
            ans2: formData.get("ans2"),
            ans3: formData.get("ans3"),
            ans4: formData.get("ans4"),
            ans5: formData.get("ans5")
        };

        try {
            const res = await fetch("/api/accuse", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await res.json();

            if (data.solved) {
                sounds.playFanfare();
                this.renderSuccess(data);
            } else {
                sounds.playAlert();
                this.renderFailure(data.message);
            }
        } catch (err) {
            console.error("Accusation error:", err);
            alert("Error submitting accusation. Ensure server is active.");
        }
    }

    renderSuccess(data) {
        this.form.classList.add("hidden");
        this.resultContainer.classList.remove("hidden");

        let timelineHtml = data.reconstruction.map(item => `
            <div class="timeline-event">
                <span class="event-time">${item.time}</span>
                <p class="event-desc">${item.event}</p>
            </div>
        `).join("");

        this.resultContainer.innerHTML = `
            <div class="verdict-banner success">
                <div class="verdict-icon">🏆</div>
                <h2 class="verdict-title">CASE SOLVED — ACCUSATION VERIFIED!</h2>
                <p class="verdict-sub">All 5 charges corroborated by 3NF Relational Database Integrity Constraints</p>
            </div>

            <div class="culprit-card">
                <div class="culprit-badge">ARREST WARRANT ISSUED</div>
                <h3>Primary Perpetrator: <span class="highlight-culprit">${data.culprit}</span></h3>
                <p>Asset Recovery Site: <strong>${data.stash_location}</strong></p>
            </div>

            <div class="reconstruction-panel">
                <h4 class="recon-title">⏱️ FORENSIC CRIME RECONSTRUCTION TIMELINE</h4>
                <div class="timeline-container">
                    ${timelineHtml}
                </div>
            </div>

            <div class="certificate-container">
                <div class="cert-border">
                    <div class="cert-header">
                        <span>🏛️ NEXASTECH FORENSIC CRIME DIVISION</span>
                        <h3>OFFICIAL CASE CLOSURE CERTIFICATE</h3>
                    </div>
                    <p class="cert-text">This certifies that the Lead Forensic Investigator has successfully resolved <strong>CASE #047 (PROJECT NIGHTFALL)</strong> through rigorous SQL data modeling, referential integrity verification, multi-table joins, and trigger audit log analysis.</p>
                    <div class="cert-grid">
                        <div class="cert-stat"><span>STATUS</span><strong>SOLVED</strong></div>
                        <div class="cert-stat"><span>EVALUATION</span><strong>100% RELATIONAL RIGOR</strong></div>
                        <div class="cert-stat"><span>PROTOTYPE</span><strong>RECOVERED (HVAC B-2)</strong></div>
                    </div>
                </div>
            </div>

            <div class="verdict-actions">
                <button type="button" class="btn btn-primary" onclick="window.accusationManager.hide()">RETURN TO CAMPUS</button>
                <button type="button" class="btn btn-outline" onclick="window.print()">PRINT CERTIFICATE</button>
            </div>
        `;
    }

    renderFailure(message) {
        this.form.classList.add("hidden");
        this.resultContainer.classList.remove("hidden");

        this.resultContainer.innerHTML = `
            <div class="verdict-banner failure">
                <div class="verdict-icon">⚠️</div>
                <h2 class="verdict-title">CASE DISMISSED BY DISTRICT ATTORNEY</h2>
                <p class="verdict-sub">${message}</p>
            </div>

            <div class="failure-advice">
                <h4>Tactical Forensic Guidance:</h4>
                <ul>
                    <li>Check <strong>VehicleLog</strong>: Compare Arjun's gate exit timestamp with the Storage swipe time.</li>
                    <li>Inspect <strong>CameraLog</strong>: Look for the exact connection drop window on CAM-04.</li>
                    <li>Query <strong>AuditLog</strong>: Examine user credentials that modified table <em>InventoryItem</em>.</li>
                    <li>Review <strong>Message</strong> table: Decrypt encrypted telecommunications.</li>
                </ul>
            </div>

            <div class="verdict-actions">
                <button type="button" class="btn btn-secondary" onclick="window.accusationManager.show()">TRY ACCUSATION AGAIN</button>
                <button type="button" class="btn btn-outline" onclick="window.accusationManager.hide()">CONTINUE INVESTIGATING</button>
            </div>
        `;
    }
}

window.accusationManager = new AccusationManager();
