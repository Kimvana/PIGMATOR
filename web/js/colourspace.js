import {
    renderRGBViewer,
    updateRGBViewer
} from "./colourspace_3d/rgb.js";
import {
    renderCIELABViewer,
    updateCIELABViewer
} from "./colourspace_3d/cielab.js";
import {
    renderOKLabViewer,
    updateOKLabViewer
} from "./colourspace_3d/oklab.js";
import {
    renderHSLViewer,
    updateHSLViewer
} from "./colourspace_3d/hsl.js";

import {
    renderHSVViewer,
    updateHSVViewer
} from "./colourspace_3d/hsv.js";

import {
    renderOKLChViewer,
    updateOKLChViewer
} from "./colourspace_3d/oklch.js";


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
    
    } else if (space === "oklab") {

        if (activeViewer === space) {
            updateOKLabViewer(data);
        } else {
            renderOKLabViewer(data);
        }

    } else if (space === "hsl") {

        if (activeViewer === space) {
            updateHSLViewer(data);
        } else {
            renderHSLViewer(data);
        }

    } else if (space === "hsv") {

        if (activeViewer === space) {
            updateHSVViewer(data);
        } else {
            renderHSVViewer(data);
        }

    } else if (space === "oklch") {

        if (activeViewer === space) {
            updateOKLChViewer(data);
        } else {
            renderOKLChViewer(data);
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