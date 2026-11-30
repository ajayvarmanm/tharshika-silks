
document.addEventListener("DOMContentLoaded", function () {

    function setupImagePreview(inputId, previewId, imageId) {

        const input = document.getElementById(inputId);
        const preview = document.getElementById(previewId);
        const previewImage = document.getElementById(imageId);

        if (!input || !preview || !previewImage) {
            return;
        }

        let currentObjectUrl = null;

        input.addEventListener("change", function () {

            const file = this.files && this.files[0];

            if (!file) {
                preview.hidden = true;
                previewImage.removeAttribute("src");

                if (currentObjectUrl) {
                    URL.revokeObjectURL(currentObjectUrl);
                    currentObjectUrl = null;
                }

                return;
            }

            if (!file.type.startsWith("image/")) {
                alert("Please select a valid image file.");
                this.value = "";
                preview.hidden = true;
                return;
            }

            if (currentObjectUrl) {
                URL.revokeObjectURL(currentObjectUrl);
            }

            currentObjectUrl = URL.createObjectURL(file);

            previewImage.src = currentObjectUrl;
            preview.hidden = false;

        });

    }

    setupImagePreview(
        "id_image",
        "galleryMainPreview",
        "galleryMainPreviewImage"
    );

    setupImagePreview(
        "id_mobile_image",
        "galleryMobilePreview",
        "galleryMobilePreviewImage"
    );

});
