window.addEventListener('turbo:load', function () {
    var picker = document.querySelector('.index-branch-picker');
    if (!picker) {
        return;
    }

    var select = picker.querySelector('select');
    var branches = document.querySelectorAll('[data-index-branch]');
    var availableBranchIds = new Set(Array.from(branches, function (branch) {
        return branch.dataset.indexBranch;
    }));

    Array.from(select.options).forEach(function (option) {
        if (!availableBranchIds.has(option.value)) {
            option.remove();
        }
    });

    if (select.options.length < 2) {
        return;
    }

    select.value = branches[0].dataset.indexBranch;
    branches.forEach(function (branch) {
        branch.hidden = branch.dataset.indexBranch !== select.value;
    });

    select.addEventListener('change', function () {
        branches.forEach(function (branch) {
            branch.hidden = branch.dataset.indexBranch !== select.value;
        });
    });

    picker.hidden = false;
});
