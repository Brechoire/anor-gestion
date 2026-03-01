// JavaScript pour l'app accounts

// Attendre que le DOM soit chargé
document.addEventListener('DOMContentLoaded', function() {
    // Confirmation avant suppression du compte
    const deleteForms = document.querySelectorAll('form[action*="delete"]');
    deleteForms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            if (!confirm('Êtes-vous sûr de vouloir supprimer votre compte ? Cette action est irréversible.')) {
                e.preventDefault();
            }
        });
    });
    
    // Auto-hide des messages après 5 secondes
    const messages = document.querySelectorAll('.messages .alert');
    messages.forEach(function(message) {
        setTimeout(function() {
            message.style.transition = 'opacity 0.5s';
            message.style.opacity = '0';
            setTimeout(function() {
                message.remove();
            }, 500);
        }, 5000);
    });
    
    // Validation du mot de passe côté client
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(function(input) {
        input.addEventListener('blur', function() {
            if (this.value.length > 0 && this.value.length < 8) {
                console.warn('Le mot de passe doit contenir au moins 8 caractères');
            }
        });
    });
});
