# BRA module (own; code from https://github.com/const-ae/linear_perturbation_prediction-Paper)
#
# Linear perturbation baseline of Ahlmann-Eltze, Huber and Anders: the simple reference that every
# perturbation predictor is compared with (BRA lint S14).
#
# Source URL:       https://github.com/const-ae/linear_perturbation_prediction-Paper
#                   benchmark/README.md, section "Reproduce some results"; scripts benchmark/src/
#                   prepare_perturbation_data.py, run_linear_pretrained_model.R, run_mean_prediction.R,
#                   run_ground_truth_for_combinatorial_perturbations.py. Archived copy: doi:10.5281/zenodo.14832393
# Retrieved:        2026-12-02
# Upstream licence: MIT (LICENSE.md, copyright 2024 Constantin Ahlmann-Eltze)
# Paper DOI:        10.1038/s41592-025-02772-6 (Ahlmann-Eltze, Huber, Anders, Nature Methods 2025)
#
# There is no package. The method is the benchmark code of the paper that proposed it, so this file calls the
# published scripts unchanged; no new algorithm. What the published linear script does (run_linear_pretrained_
# model.R): pseudobulk per condition, subtract the control mean, embed genes and perturbations by PCA of the
# training data (--pca_dim 10), fit a ridge-regularized linear map between the two embeddings
# (--ridge_penalty 0.1, function solve_y_axb), and predict every condition.
#
# Adapted from the source: (1) the README shell commands are run with system2; (2) the seed is 42 instead of
# the README's 1, on the data split and on both model scripts; (3) the working folder is a variable (the README
# uses /tmp/working_dir); (4) the mean-prediction call is not in the README; its arguments are those of the
# script's own argument parser; (5) in the README's result-reading code the folder names were made to match the
# result ids used above, the scGPT and GEARS rows were left out, and the final plot was replaced by a
# printed table of medians over the held-out perturbations.
# Before running: clone the repository; in benchmark/ start R 4.4.1 and run renv::restore(); create the conda
# environment for the Python steps (conda env create --file conda_environments/gears_env2.yml) and activate it.
# The R scripts set BASILISK_EXTERNAL_CONDA to a path on the authors' cluster; change or remove that line.
# Input format: the scripts read data/gears_pert_data/<dataset>/perturb_processed.h5ad (GEARS format, column
# "condition" with a "ctrl" group). prepare_perturbation_data.py downloads the Adamson data in that format.

set.seed(42)

benchmark_dir <- "path/to/linear_perturbation_prediction-Paper/benchmark"
working_dir <- "path/to/working_dir"                       # any folder outside the repository
split_id <- "seed_42_adamson_split"

run <- function(command, args) {
  message(paste(c(command, args), collapse = " "))
  status <- system2(command, args)
  if (status != 0) stop("command failed: ", command)
}

old_wd <- setwd(benchmark_dir)
dir.create(file.path(working_dir, "results"), recursive = TRUE, showWarnings = FALSE)
dir.create(file.path("data", "gears_pert_data"), recursive = TRUE, showWarnings = FALSE)

# ---- 1. download the data and split the perturbations into train, test and validation ------------------------
run("python3", c("src/prepare_perturbation_data.py",
                 "--dataset_name", "adamson",
                 "--seed", "42",
                 "--working_dir", working_dir,
                 "--result_id", split_id))

# ---- 2. the linear model with gene and perturbation embeddings from the training data ------------------------
run("Rscript", c("--no-restore", "src/run_linear_pretrained_model.R",
                 "--dataset_name", "adamson",
                 "--test_train_config_id", split_id,
                 "--pca_dim", "10",
                 "--gene_embedding", "training_data",
                 "--pert_embedding", "training_data",
                 "--seed", "42",
                 "--working_dir", working_dir,
                 "--result_id", "linear_results"))

# ---- 3. the mean prediction: the mean of the training conditions for every perturbation ----------------------
run("Rscript", c("--no-restore", "src/run_mean_prediction.R",
                 "--dataset_name", "adamson",
                 "--test_train_config_id", split_id,
                 "--seed", "42",
                 "--working_dir", working_dir,
                 "--result_id", "mean_results"))

# ---- 4. the observed expression per perturbation -------------------------------------------------------------
run("python3", c("src/run_ground_truth_for_combinatorial_perturbations.py",
                 "--dataset_name", "adamson",
                 "--test_train_config_id", split_id,
                 "--working_dir", working_dir,
                 "--result_id", "ground_truth_results"))
setwd(old_wd)

# ---- 5. read the results and score them, as benchmark/README.md shows ----------------------------------------
library(tidyverse)

results_dir <- file.path(working_dir, "results")
test_train <- rjson::fromJSON(file = file.path(results_dir, split_id)) %>%
  enframe(name = "train", value = "perturbation") %>%
  unnest(perturbation)

load_results <- function(path){
  preds <- rjson::fromJSON(file = file.path(path, "all_predictions.json"))
  names <- rjson::fromJSON(file = file.path(path, "gene_names.json"))
  tibble(perturbation = names(preds), prediction = unname(preds), gene = list(names)) %>%
    unnest(c(prediction, gene)) %>%
    mutate(perturbation = map_chr(str_split(perturbation, pattern = "[+_]", n = 2), \(x) {
      tmp <- if(all(x == "ctrl" | x == "")) "ctrl" else if(length(x) == 2) x else c(x, "ctrl")
      paste0(tmp, collapse = "+")
    }))
}

ground_truth <- load_results(file.path(results_dir, "ground_truth_results")) %>%
  rename(truth = prediction)
preds <- bind_rows(linear = load_results(file.path(results_dir, "linear_results")),
                   mean = load_results(file.path(results_dir, "mean_results")),
                   .id = "method")

highest_expr_genes <- ground_truth %>%
  filter(perturbation == "ctrl") %>%
  slice_max(truth, n = 1000) %>%
  select(gene, baseline = truth)

res <- inner_join(preds, ground_truth, by = c("gene", "perturbation")) %>%
  inner_join(highest_expr_genes, by = "gene") %>%
  summarize(dist = sqrt(sum((truth - prediction)^2)),
            pearson_delta = cor(prediction - baseline, truth - baseline),
            .by = c("perturbation", "method"))

# Held-out perturbations only. Add the predictions of GEARS, scGPT, CPA or STATE as further rows of `preds`
# (same JSON layout) to compare a model with these baselines on the same split.
res %>%
  inner_join(test_train, by = "perturbation") %>%
  filter(train != "train") %>%
  summarize(median_dist = median(dist), median_pearson_delta = median(pearson_delta, na.rm = TRUE),
            n_perturbations = n(), .by = "method") %>%
  print()

# Double perturbations: the paper's additive baseline is benchmark/src/run_additive_model.py (same arguments
# as above; the paper ran it on the Norman data set, dataset name norman_from_scfoundation).
