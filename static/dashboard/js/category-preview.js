
document.addEventListener("DOMContentLoaded", function () {
    const imageInput = document.getElementById("id_image");
    const previewContainer = document.getElementById("categoryImagePreview");
    const previewImage = document.getElementById("categoryPreviewImage");

    if (!imageInput || !previewContainer || !previewImage) {
        return;
    }

    imageInput.addEventListener("change", function () {
        const file = this.files && this.files[0];

        if (!file) {
            previewImage.src = "";
            previewContainer.hidden = true;
            return;
        }

        if (!file.type.startsWith("image/")) {
            alert("Please select a valid image file.");
            this.value = "";
            previewImage.src = "";
            previewContainer.hidden = true;
            return;
        }

        const imageUrl = URL.createObjectURL(file);

        previewImage.onload = function () {
            previewContainer.hidden = false;
            URL.revokeObjectURL(imageUrl);
        };

        previewImage.onerror = function () {
            previewContainer.hidden = true;
            URL.revokeObjectURL(imageUrl);
            alert("Unable to preview this image.");
        };

        previewImage.src = imageUrl;
    });
});
