window.exportPigmatorLink = async function (queryString) {

    const url = new URL(window.location.href);

    // Remove existing query parameters and fragments.
    url.search = "";
    url.hash = "";

    // Apply the newly generated parameters.
    url.search = queryString;

    try {
        await navigator.clipboard.writeText(url.toString());

        return true;

    } catch (error) {

        console.error("Could not copy PIGMATOR link:", error);

        return false;
    }
};
