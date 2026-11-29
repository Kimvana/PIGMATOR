export function createInterpolationTraces(data) {

    const outlineTraces = [];
    const colourTraces = [];

    const count = data.interpolation_colours.length;

    const traces = [];

    for (let i = 0; i < count - 1; i++) {

        const x = [
            data.interpolation_x[i],
            data.interpolation_x[i + 1]
        ];

        const y = [
            data.interpolation_y[i],
            data.interpolation_y[i + 1]
        ];

        const z = [
            data.interpolation_z[i],
            data.interpolation_z[i + 1]
        ];

        // outlineTraces.push({
        // traces.push({
        //     type: "scatter3d",
        //     mode: "lines",
        //     x, y, z,

        //     line: {
        //         color: "#000000",
        //         width: 7
        //     },

        //     hoverinfo: "skip",
        //     showlegend: false
        // });

        // colourTraces.push({
        traces.push({
            type: "scatter3d",
            mode: "lines",
            x, y, z,

            line: {
                color: data.interpolation_colours[i],
                width: 5
            },

            hoverinfo: "skip",
            showlegend: false
        });
    }

    // return [
    //     ...outlineTraces,
    //     ...colourTraces
    // ];
    return traces;
}


// export async function updateInterpolationPath(data) {

//     const graph = document.getElementById(
//         "colour-space-viewer"
//     );

//     // The waypoint trace is always the final trace.
//     const oldPathCount = graph.data.length - 1;

//     if (oldPathCount > 0) {
//         await Plotly.deleteTraces(
//             graph,
//             Array.from(
//                 { length: oldPathCount },
//                 (_, i) => i
//             )
//         );
//     }

//     const newTraces = createInterpolationTraces(data);

//     if (newTraces.length > 0) {
//         await Plotly.addTraces(
//             graph,
//             newTraces,
//             0
//         );
//     }
// }