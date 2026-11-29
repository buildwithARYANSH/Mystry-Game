/**
 * SQL Detective — Interactive Dialogue & Evidence Inspection System
 * Manages forensic evidence cards, suspect interrogation dialogs, and briefing popups.
 */

class DialogueSystem {
    constructor() {
        this.modal = document.getElementById("dialogueModal");
        this.modalTitle = document.getElementById("modalTitle");
        this.modalBadge = document.getElementById("modalBadge");
        this.modalAvatar = document.getElementById("modalAvatar");
        this.modalBody = document.getElementById("modalBody");
        this.modalQueryBox = document.getElementById("modalQueryBox");
        this.modalQueryCode = document.getElementById("modalQueryCode");
        this.modalLoadQueryBtn = document.getElementById("modalLoadQueryBtn");
        this.modalCloseBtn = document.getElementById("modalCloseBtn");

        this.initEvents();
    }

    initEvents() {
        if (this.modalCloseBtn) {
            this.modalCloseBtn.addEventListener("click", () => this.hide());
        }

        // Close on escape key or clicking backdrop
        window.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && this.isOpen()) {
                this.hide();
            }
        });

        if (this.modal) {
            this.modal.addEventListener("click", (e) => {
                if (e.target === this.modal) {
                    this.hide();
                }
            });
        }
    }

    isOpen() {
        return this.modal && !this.modal.classList.contains("hidden");
    }

    hide() {
        if (this.modal) {
            this.modal.classList.add("hidden");
        }
    }

    showEvidence(evidence) {
        sounds.playInteract();
        this.modalTitle.textContent = evidence.title || evidence.name;
        this.modalBadge.textContent = `ROOM: ${evidence.roomNumber} • ${evidence.type || 'EVIDENCE'}`;
        this.modalBadge.className = "modal-badge badge-warning";
        this.modalAvatar.textContent = evidence.icon || "🔍";

        this.modalBody.innerHTML = `
            <div class="forensic-dossier">
                <p class="forensic-desc">${evidence.description}</p>
                <div class="forensic-meta">
                    <span class="meta-tag">🔍 Artifact ID: <strong>${evidence.id}</strong></span>
                    <span class="meta-tag">📍 Location: <strong>${evidence.roomNumber}</strong></span>
                    ${evidence.clueId ? `<span class="meta-tag tag-clue">Linked to: <strong>${evidence.clueId}</strong></span>` : ''}
                </div>
            </div>
        `;

        if (evidence.suggestedQuery) {
            this.modalQueryBox.classList.remove("hidden");
            this.modalQueryCode.textContent = evidence.suggestedQuery;
            this.modalLoadQueryBtn.onclick = () => {
                window.terminal.setQuery(evidence.suggestedQuery);
                window.terminal.runQuery();
                this.hide();
            };
        } else {
            this.modalQueryBox.classList.add("hidden");
        }

        this.modal.classList.remove("hidden");
    }

    showNPC(npc) {
        sounds.playInteract();
        this.modalTitle.textContent = `${npc.name} (${npc.role})`;
        this.modalBadge.textContent = `ZONE: ${npc.zone} • BADGE: ${npc.badge}`;
        this.modalBadge.className = "modal-badge badge-cyan";
        this.modalAvatar.textContent = npc.avatarIcon || "👤";

        this.modalBody.innerHTML = `
            <div class="forensic-dossier">
                <div class="npc-quote-box">
                    <span class="quote-mark">“</span>
                    <p class="npc-quote">${npc.quote}</p>
                </div>
                <div class="forensic-notes">
                    <h4>Chief Forensic Investigator Notes:</h4>
                    <p>${npc.clueHint}</p>
                </div>
            </div>
        `;

        if (npc.targetQuery) {
            this.modalQueryBox.classList.remove("hidden");
            this.modalQueryCode.textContent = npc.targetQuery;
            this.modalLoadQueryBtn.onclick = () => {
                window.terminal.setQuery(npc.targetQuery);
                window.terminal.runQuery();
                this.hide();
            };
        } else {
            this.modalQueryBox.classList.add("hidden");
        }

        this.modal.classList.remove("hidden");
    }

    showBriefing() {
        sounds.playAlert();
        this.modalTitle.textContent = "CASE #047: PROJECT NIGHTFALL BRIEFING";
        this.modalBadge.textContent = "SECURITY CLEARANCE: TOP SECRET";
        this.modalBadge.className = "modal-badge badge-danger";
        this.modalAvatar.textContent = "🚨";

        this.modalBody.innerHTML = `
            <div class="briefing-content">
                <p class="briefing-lead">At <strong>23:47:00</strong>, the proprietary <strong>Quantum Processing Core X-17</strong> vanished from the secure cradle in <strong>LAB-302</strong>.</p>
                
                <div class="briefing-facts">
                    <div class="fact-item">
                        <span class="fact-icon">🏢</span>
                        <div><strong>Incident Scene:</strong> Research Lab 302 (North Campus Wing).</div>
                    </div>
                    <div class="fact-item">
                        <span class="fact-icon">👥</span>
                        <div><strong>Personnel Present:</strong> Security asserts nobody entered or left during the incident.</div>
                    </div>
                    <div class="fact-item">
                        <span class="fact-icon">⚡</span>
                        <div><strong>The Relational Contradiction:</strong> Card #104 badged into Storage at 23:44, but vehicle gate logs show its owner already left at 23:42!</div>
                    </div>
                    <div class="fact-item">
                        <span class="fact-icon">💾</span>
                        <div><strong>Database Cover-up:</strong> Inventory records were modified at 23:52 by <code>admin_02</code> to disguise the theft.</div>
                    </div>
                </div>

                <p class="briefing-callout"><strong>Your Mission:</strong> Navigate the facility, examine physical & digital evidence, write SQL queries against the 18 normalized tables, and unmask the real perpetrator!</p>
            </div>
        `;

        this.modalQueryBox.classList.remove("hidden");
        const initQuery = "SELECT * FROM AccessLog WHERE entry_time BETWEEN '23:35:00' AND '23:55:00' ORDER BY entry_time;";
        this.modalQueryCode.textContent = initQuery;
        this.modalLoadQueryBtn.onclick = () => {
            window.terminal.setQuery(initQuery);
            window.terminal.runQuery();
            this.hide();
        };

        this.modal.classList.remove("hidden");
    }
}

window.dialogueSystem = new DialogueSystem();
