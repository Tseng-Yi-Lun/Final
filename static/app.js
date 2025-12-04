document.addEventListener("DOMContentLoaded", () => {
    const addBtn = document.getElementById("addCategoryBtn");
    const modal = document.getElementById("addCategoryModal");
    const cancelBtn = document.getElementById("cancelAddCategory");

    if (addBtn && modal && cancelBtn) {
        addBtn.addEventListener("click", () => {
            modal.classList.remove("hidden");
        });

        cancelBtn.addEventListener("click", () => {
            modal.classList.add("hidden");
        });

        // 點背景關閉
        modal.addEventListener("click", (e) => {
            if (e.target === modal) {
                modal.classList.add("hidden");
            }
        });
    }
});
