document.addEventListener('DOMContentLoaded', () => {
    const splash = document.querySelector('.splash-screen');
    const mainContent = document.querySelector('#main-content');
    
    // Hide main content initially
    if(mainContent) mainContent.style.opacity = '0';

    setTimeout(() => {
        if(splash) {
            splash.classList.add('fade-out');
            
            // After splash fades, reveal main content or redirect
            setTimeout(() => {
                splash.style.display = 'none';
                if(mainContent) {
                    mainContent.style.opacity = '1';
                    mainContent.style.transition = 'opacity 0.5s ease-in';
                }
                // If we are on index.html, redirect to home.html
                if(window.location.pathname === '/' || window.location.pathname === '/index') {
                    window.location.href = '/home';
                }
            }, 1000); // Wait for transform to finish
        }
    }, 2000); // 2 seconds splash as requested
});
