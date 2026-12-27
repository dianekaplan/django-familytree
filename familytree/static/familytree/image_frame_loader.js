(function () {
    function preloadImage(src) {
        return new Promise(function (resolve) {
            var image = new Image();
            var complete = false;

            function finish(failed) {
                if (complete) {
                    return;
                }
                complete = true;
                image.onload = null;
                image.onerror = null;
                if (failed) {
                    console.error('Unable to preload gallery image:', src);
                }
                resolve();
            }

            image.onload = function () {
                finish(false);
            };
            image.onerror = function () {
                finish(true);
            };
            image.src = src;

            if (image.complete) {
                finish(image.naturalWidth === 0);
            }
        });
    }

    document.addEventListener('turbo:before-frame-render', function (event) {
        if (!event.target || event.target.id !== 'image-frame' || !event.detail.newFrame) {
            return;
        }

        var image = event.detail.newFrame.querySelector('.image-frame-img');
        var render = event.detail.render;
        if (!image || !render) {
            return;
        }

        var imageSrc = image.currentSrc || image.src;
        event.detail.render = async function (currentFrame, newFrame) {
            await preloadImage(imageSrc);
            await render(currentFrame, newFrame);
        };
    });
})();
