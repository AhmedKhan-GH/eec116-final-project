# EEC 116 Final Project

TSMC 0.18 µm (λ = 0.09 µm) chip layout in magic, simulated with irsim.

| Folder | Contents |
|---|---|
| `submit/` | `eec116_final.zip` (the Canvas submission), `run_checkoff.sh`, `set_stepsize.sh` |
| `build/` | all `.mag` layouts and the scripts that generate and check them |
| `report/` | `final_report.pdf`, its LaTeX source and figures, and the checkoff guide |
| `spec/` | saved project pages, `tbtest.cmd`, `1clk.cmd` |

## Run the checkoff on a course workstation

```
git clone https://github.com/AhmedKhan-GH/eec116-final-project.git
cd eec116-final-project/submit
./run_checkoff.sh            # stepsize from the zip (3.18 ns)
./run_checkoff.sh 3.20       # try another stepsize without changing the zip
```

By hand:

```
mkdir ~/practice && cd ~/practice
cp ~/eec116-final-project/submit/eec116_final.zip . && unzip eec116_final.zip
cp ~/eec116-final-project/spec/tbtest.cmd ~/eec116-final-project/spec/1clk.cmd .
magic116 top.mag             # in magic: extract all, then quit
ext2sim116 top
irsim116 top.sim @ tbtest.cmd
```

A pass has no `Assertion failed` and no `pending events` lines.
