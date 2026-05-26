document.addEventListener('DOMContentLoaded', () => {
    const grid = document.querySelector('#post-grid');
    const sentinel = document.querySelector('#scroll-sentinel');
    const loader = document.querySelector('#scroll-loader');
    const loadMoreButton = document.querySelector('#load-more-btn');

    if (!grid || !sentinel) {
        return;
    }

    let nextPage = grid.dataset.nextPage;
    let isLoading = false;
    const shouldLoop = grid.dataset.loop === 'true';

    const updateLoadMoreButton = () => {
        if (!loadMoreButton) {
            return;
        }

        loadMoreButton.classList.toggle('d-none', !nextPage);
    };

    const loadMorePosts = async () => {
        if (!nextPage && shouldLoop) {
            nextPage = '1';
            grid.dataset.nextPage = nextPage;
        }

        if (!nextPage || isLoading) {
            updateLoadMoreButton();
            return;
        }

        isLoading = true;
        loader?.classList.remove('d-none');
        loadMoreButton?.setAttribute('disabled', 'disabled');

        const params = new URLSearchParams();
        params.set('page', nextPage);
        if (grid.dataset.query) {
            params.set('q', grid.dataset.query);
        }
        if (grid.dataset.category) {
            params.set('category', grid.dataset.category);
        }

        try {
            const response = await fetch(`/?${params.toString()}`, {
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
            });

            if (!response.ok) {
                throw new Error('Could not load posts');
            }

            const html = await response.text();
            if (html.trim()) {
                grid.insertAdjacentHTML('beforeend', html);
            }

            nextPage = response.headers.get('X-Next-Page') || '';
            if (!nextPage && shouldLoop) {
                nextPage = '1';
            }
            grid.dataset.nextPage = nextPage;
        } catch (error) {
            console.error(error);
        } finally {
            isLoading = false;
            loader?.classList.add('d-none');
            loadMoreButton?.removeAttribute('disabled');
            updateLoadMoreButton();
        }
    };

    const isNearBottom = () => (
        window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 700
    );

    const handleScroll = () => {
        if (isNearBottom()) {
            loadMorePosts();
        }
    };

    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver((entries) => {
            if (entries[0].isIntersecting) {
                loadMorePosts();
            }
        }, {
            rootMargin: '700px',
        });

        observer.observe(sentinel);
    }

    window.addEventListener('scroll', handleScroll, { passive: true });
    loadMoreButton?.addEventListener('click', loadMorePosts);
    updateLoadMoreButton();
    handleScroll();
});
