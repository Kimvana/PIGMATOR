import {
    renderRGBViewer,
    updateRGBViewer
} from "./colourspace_3d/rgb.js";
import {
    renderCIELABViewer,
    updateCIELABViewer
} from "./colourspace_3d/cielab.js";


// Currently displayed viewer.
let activeViewer = "xy";


export function renderSelectedColourspace(space, data) {

    if (space === "rgb") {

        if (activeViewer === space) {
            updateRGBViewer(data);
        } else {
            renderRGBViewer(data);
        }

    } else if (space === "cielab") {

        if (activeViewer === space) {
            updateCIELABViewer(data);
        } else {
            renderCIELABViewer(data);
        }
    
    } else {

        throw new Error(
            `Unsupported colour space: ${space}`
        );
    }

    activeViewer = space;
}


export function setActiveColourspace(space) {

    activeViewer = space;
}


// Expose the interface to Python.

window.renderSelectedColourspace = renderSelectedColourspace;
window.setActiveColourspace = setActiveColourspace;