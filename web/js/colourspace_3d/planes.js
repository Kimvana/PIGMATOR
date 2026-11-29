export function createRGBPlaneTraces(planes) {

    const planeNames = ["xy", "xz", "yz"];

    return planeNames.map(name => {

        const plane = planes[name];

        return {
            type: "mesh3d",
            name: `${name.toUpperCase()} plane`,

            x: plane.x,
            y: plane.y,
            z: plane.z,

            i: plane.i,
            j: plane.j,
            k: plane.k,

            vertexcolor: plane.colours,

            opacity: 0.5,

            flatshading: false,

            lighting: {
                ambient: 1,
                diffuse: 0,
                specular: 0,
                roughness: 1,
                fresnel: 0
            },

            hoverinfo: "skip",
            showlegend: false
        };
    });
}

export function updateRGBPlane(name, plane) {

    const graph = document.getElementById(
        "colour-space-viewer"
    );

    const indices = {
        xy: 0,
        xz: 1,
        yz: 2
    };

    const traceIndex = indices[name];

    if (traceIndex === undefined) {
        throw new Error(`Unknown plane: ${name}`);
    }

    Plotly.restyle(
        graph,
        {
            x: [plane.x],
            y: [plane.y],
            z: [plane.z],
            i: [plane.i],
            j: [plane.j],
            k: [plane.k],
            vertexcolor: [plane.colours]
        },
        [traceIndex]
    );
}

window.updateRGBPlane = updateRGBPlane;
