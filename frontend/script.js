// ===============================
// SEND REPORT (FINAL, UI-CLEAN)
// ===============================

document.getElementById('submitBtn').addEventListener('click', async () => {

    const descInput = document.getElementById('descInput');
    const photoInput = document.getElementById('photoInput');
    const submitBtn = document.getElementById('submitBtn');

    const desc = descInput.value.trim();
    const file = photoInput.files[0];

    if (!desc || !file) {
        showToast("Please upload a photo and enter description");
        return;
    }

    if (!navigator.geolocation) {
        showToast("Geolocation not supported");
        return;
    }

    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
    showLoading();

    navigator.geolocation.getCurrentPosition(async (position) => {

        const lat = position.coords.latitude;
        const lon = position.coords.longitude;
        const mapsLink = `https://www.google.com/maps?q=${lat},${lon}`;

        let locationText = `${lat.toFixed(5)}, ${lon.toFixed(5)}`;

        try {
            const geoRes = await fetch(
                `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}`
            );
            const geoData = await geoRes.json();
            if (geoData.display_name) {
                locationText = geoData.display_name;
            }
        } catch (_) {}

        const formData = new FormData();
        formData.append("to", "mukeshmodel08@gmail.com");
        formData.append("subject", "New Civic Issue Reported");
        formData.append("desc", desc);
        formData.append("locationText", locationText);
        formData.append("mapsLink", mapsLink);
        formData.append("image", file);

        try {
            const res = await fetch("/api/send_email", {
                method: "POST",
                body: formData
            });

            const data = await res.json();

            if (!data.success) {
                showToast("Report saved but email was not sent");
                return;
            }

            showSuccessPopup(
                "Civic Issue",
                desc,
                data.attachmentUrl || URL.createObjectURL(file),
                locationText,
                mapsLink
            );

            showToast("✅ Report emailed successfully");

            // Add marker to map
            L.marker([lat, lon])
                .addTo(map)
                .bindPopup("Reported Issue")
                .openPopup();

        } catch (err) {
            console.error(err);
            showToast("❌ Failed to send report");
        } finally {
            hideLoading();
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fas fa-paper-plane"></i> Send Report';
        }

    }, () => {
        hideLoading();
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="fas fa-paper-plane"></i> Send Report';
        showToast("Location access denied");
    });
});
