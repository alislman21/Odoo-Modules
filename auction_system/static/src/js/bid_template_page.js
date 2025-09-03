/** @odoo-module **/

import publicWidget from '@web/legacy/js/public/public_widget';

publicWidget.registry.AuctionBid = publicWidget.Widget.extend({
    selector: "#main_content",

    events: {
        "click #submit_bid": "_onSubmitBid"
    },

    _onSubmitBid: async function (event) {
        event.preventDefault();

        const submitButton = event.currentTarget;
        const amountInput = document.querySelector('#bid_amount');
        const amount = amountInput.value;
        const minBid = parseFloat(document.querySelector('#min_bid').textContent);
        const auctionId = submitButton.dataset.auctionId;

        // Input validation
        if (!amount || parseFloat(amount) <= minBid) {
            this._showBootstrapModal("Please enter a valid bid amount. Minimum bid: $" + minBid, 'error');
            return;
        }

        // Disable button
        submitButton.disabled = true;
        submitButton.insertAdjacentHTML('afterbegin', '<span class="o_loader me-2"></span>');
        
        try {
            const response = await fetch(`/auction/${auctionId}/bid`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ bid_amount: parseFloat(amount) })
            });

            const data = await response.json();

            if (data.status === "success") {
                this._showBootstrapModal("Your bid has been placed successfully!", 'success');
                amountInput.value = '';
            } else if (data.status === "error") {
                this._showBootstrapModal("Failed to submit bid: " + (data.message || 'Unknown error'), 'error');
            } else {
                this._showBootstrapModal("Failed to submit bid.", 'error');
            }
        } catch (error) {
            console.error("Error submitting bid:", error);
            this._showBootstrapModal("An error occurred while submitting the bid.", 'error');
        } finally {
            // Re-enable button
            submitButton.disabled = false;
            const loader = submitButton.querySelector('.o_loader');
            if (loader) {
                loader.remove();
            }
        }
    },

    _showBootstrapModal: function(message, type) {
        // Create modal HTML dynamically
        const modalHTML = `
            <div class="modal fade" id="bidStatusModal" tabindex="-1">
                <div class="modal-dialog modal-dialog-centered">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Bid Status</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body text-center">
                            <h4 style="color: ${type === 'success' ? 'green' : 'red'}">${message}</h4>
                        </div>
                        <div class="modal-footer justify-content-center">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if any
        const existingModal = document.querySelector('#bidStatusModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        // Add modal to body
        document.body.insertAdjacentHTML('beforeend', modalHTML);
        
        // Show modal using Bootstrap
        const modalElement = document.querySelector('#bidStatusModal');
        const modal = new bootstrap.Modal(modalElement);
        modal.show();
        
        // Remove modal from DOM after it's hidden
        modalElement.addEventListener('hidden.bs.modal', function () {
            this.remove();
            location.reload(); // Reload page to reflect new bid
        });
    }
});