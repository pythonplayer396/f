
document.addEventListener('DOMContentLoaded', function() {
    // Search functionality
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const transcriptCards = document.querySelectorAll('.transcript-card');
            
            transcriptCards.forEach(card => {
                const ticketNumber = card.dataset.ticket.toLowerCase();
                const category = card.dataset.category.toLowerCase();
                const cardText = card.textContent.toLowerCase();
                
                if (ticketNumber.includes(searchTerm) || 
                    category.includes(searchTerm) || 
                    cardText.includes(searchTerm)) {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                }
            });
        });
    }
    
    // Add smooth scroll behavior
    document.documentElement.style.scrollBehavior = 'smooth';
    
    // Add loading animation for view buttons
    const viewButtons = document.querySelectorAll('.view-btn');
    viewButtons.forEach(button => {
        button.addEventListener('click', function() {
            const originalText = this.innerHTML;
            this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
            
            // Reset after 2 seconds (in case the new tab doesn't open)
            setTimeout(() => {
                this.innerHTML = originalText;
            }, 2000);
        });
    });
});
