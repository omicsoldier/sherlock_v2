# Running the Fu et al. 2025 model on this panel

Fu et al. 2025 ([DOI](https://doi.org/10.1021/acs.jcim.4c02438)) publish the
dual-branch architecture and the training data, **but not the trained weights**,
so the model has to be trained before it can score anything. These are the
scripts that connect this project's candidates to their code; the model itself,
its data and its licence stay with its authors.

Training to convergence wants a GPU. The run that produced
[`../../docs/reports/fu_activity.md`](../../docs/reports/fu_activity.md) was
CPU-only and stopped unconverged, which is why that report separates what was
stable from what was not (D68).

## Steps

```bash
export FU_WORKDIR=~/fu_work && mkdir -p "$FU_WORKDIR" && cd "$FU_WORKDIR"
```

```bash
git clone https://github.com/Drjiashun/Dual-Branch-Neural-Network_Cas13a
```

```bash
unrar x Dual-Branch-Neural-Network_Cas13a/data/LwaCas13a_Regression_Data.rar .
```

Their code needs `numpy`, `pandas`, `scikit-learn`, `torch` and `scipy`; the
versions they pin are in their `requirements.txt`. Newer ones worked here.

Train, having first uncommented the `torch.save` line in their regression script
so the weights are kept — it is commented out in the original:

```bash
cd Dual-Branch-Neural-Network_Cas13a/code && python LwaCas13a_Regression_Model.py
```

Then, from this repository, write the candidates into the CSV their encoders
expect, and encode them with **their own two scripts**, unmodified except for the
empty file paths:

```bash
python tools/fu_model/01_prepare_csv.py
```

The two encoders are `one-hot_2D_Encoding.py` and
`Descriptive Features Extraction.py`. Point the first at
`$FU_WORKDIR/nuestras_guias.csv` and have it write `nuestras_onehot.pkl`; point
the second at the same CSV and have it write `nuestras_feats.csv`. Using their
encoders rather than reimplementing them is deliberate: the 99 descriptive
features were selected by their analysis from 1553, and a reimplementation would
have to guess which 99.

```bash
python tools/fu_model/02_predict.py
```

```bash
python workflow/31_fu_activity.py --predicciones "$FU_WORKDIR/predicciones_fu.csv"
```

## Three things worth knowing before reading the output

- **The weights are not in this repository.** They are ~20 MB of trained
  parameters that belong to a model that is not ours, and they are reproducible
  from the steps above.
- **Fu's training data is Metsky et al. 2022**, which is also where ADAPT's
  activity predictor comes from. The two scores are the same evidence read by two
  architectures, not two independent measurements.
- **A plateau in validation Pearson is not convergence.** Between epoch 12 and
  epoch 19 the aggregate metric did not move while within-gene rank order changed
  in four of six genes. Score at two epochs and compare before trusting any fine
  ordering (D68).

## Running the training on a GPU

`../../env/fu-gpu.yml` is a separate environment for exactly this. It is separate
on purpose: PyTorch and the CUDA runtime are about 3 GB, and none of the 36
pipeline modules need them.

```bash
conda env create -f env/fu-gpu.yml
```

```bash
conda activate fu-gpu
```

Check the GPU is actually visible before training anything, because a CPU build
of PyTorch installs without complaint and trains at the speed of no GPU at all:

```bash
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

That must print `True` and the card's name. If it prints `False`, the environment
resolved to a CPU build; recreate it and check that `conda list pytorch` shows a
build string starting with `cuda`.

Then follow the steps above, with their training script pointed at the GPU. On an
RTX 4060 the 150 epochs are minutes rather than the two hours that got 27 epochs
on a cloud CPU, which is the difference between a score worth reporting and the
half-trained one in `../../docs/reports/fu_activity.md`.

### Doing all of it in one command

```bash
conda activate fu-gpu
```

```bash
bash tools/fu_model/00_train_and_score.sh
```

That runs the six steps above in order, and exists because one of them is editing
somebody else's file, which is easy to forget. It is idempotent: it will not
re-clone or re-train. To re-train, delete the `.pt` it found.

Two paths inside Fu et al.'s repository are discovered rather than assumed — the
weights file their training script writes, and their encoding script — because
this repository was written without their tree available to read. If either
cannot be found, the script stops and says what to look for instead of guessing.
