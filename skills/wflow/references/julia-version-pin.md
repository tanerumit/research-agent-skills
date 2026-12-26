# Julia initialization troubleshooting

Record the Julia executable and version, Wflow release, active project and last completed log event. Check CPU and I/O activity, prior compile time in this environment and whether an identical short run advances. A quiet log or memory reading alone cannot identify the cause.

In issue #884 a Wflow v1.0 run stalled after loading leaf area index. The reporter confirmed that Julia 1.11.7 worked in their case. Consider that combination for a controlled reproduction when versions and symptoms match. Preserve the project environment and compare initialization and timestep progress. The upstream discussion leaves the cause uncertain. Use the project's tested toolchain for other releases. [Issue and resolution](https://github.com/Deltares/Wflow.jl/issues/884)
