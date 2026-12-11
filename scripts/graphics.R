library(tidyverse)
library(scales)
library(ggplot2)
library(tidyr)


# set directory (run from repository root, or change this path)
setwd("/Users/pburnham/Documents/GitHub/barra_python/")

#################################################################
# FILES AND FIGURE SETTINGS

# Copy the two CSVs from each completed case study run into these folders.
case_files <- list(
  mac_studio = c(time = "macstudio_comparison/case_study_time_memory.csv",
                 accuracy = "macstudio_comparison/case_study_accuracy.csv"),
  macbook_pro = c(time = "macbook_comparison/case_study_time_memory.csv",
                  accuracy = "macbook_comparison/case_study_accuracy.csv")
)
sweep_file <- "resolution_sweep_macstudio_3libraries.csv"
figure_dir <- "figures"
dir.create(figure_dir, showWarnings = FALSE, recursive = TRUE)
expected_case_reps <- 20
expected_sweep_reps <- 3

library_colors <- c("GDAL" = "#00BCEB",
                    "Rasterio" = "#910052",
                    "Spacetime" = "#42966B")
case_stages <- c("input_prep", "monthly_delta", "final_estimate_write", "total")
case_labels <- c("Input\nPreparation", "Monthly\nDelta", "Final Estimate\n& Write", "Total")

# Keep the original figure styling. Save vector PDFs for publication.
case_theme <- theme_classic(base_size = 18) +
  theme(legend.position = "none",
        axis.text.x = element_text(angle = 45, hjust = 1),
        strip.background = element_blank(),
        strip.text = element_text(size = 14),
        axis.line = element_line(linewidth = 0.8))

save_plot <- function(p, filename, width, height) {
  print(p)
  ggsave(file.path(figure_dir, paste0(filename, ".pdf")),
         plot = p, width = width, height = height, units = "in")
}

#################################################################
# CASE STUDY: MAC STUDIO (MAIN TEXT) AND MACBOOK PRO (SUPPLEMENT)

# Read and plot each machine independently. Never pool machine replicates.
for (machine_name in names(case_files)) {
  files <- case_files[[machine_name]]
  if (!all(file.exists(files))) {
    warning("Skipping ", machine_name, ": missing ",
            paste(files[!file.exists(files)], collapse = ", "))
    next
  }
  dat <- read.csv(files[["time"]], stringsAsFactors = FALSE)
  accuracy <- read.csv(files[["accuracy"]], stringsAsFactors = FALSE)
  stopifnot(nrow(dat) > 0, nrow(accuracy) > 0)
  
  dat$machine <- machine_name
  accuracy$machine <- machine_name
  stopifnot(!anyDuplicated(dat[c("replicate", "library", "stage")]),
            !anyDuplicated(accuracy[c("replicate", "library")]))

  # Report ALL validation outcomes before selecting complete, matched trials.
  print(dat %>% filter(stage == "total") %>% count(library, replicate_validation))
  print(accuracy %>% count(library, validation))
  complete_reps <- dat %>%
    group_by(replicate) %>%
    summarise(complete = n() == 12 &&
                setequal(library, names(library_colors)) &&
                setequal(stage, case_stages) &&
                all(replicate_validation == "match"), .groups = "drop") %>%
    filter(complete) %>% pull(replicate)
  accuracy_reps <- accuracy %>% group_by(replicate) %>%
    summarise(complete = n() == 2 &&
                setequal(library, c("Spacetime", "Rasterio")) &&
                all(validation == "match"), .groups = "drop") %>%
    filter(complete) %>% pull(replicate)
  valid_reps <- intersect(complete_reps, accuracy_reps)
  if (length(valid_reps) != expected_case_reps) {
    warning(machine_name, ": ", length(valid_reps), " validated complete replicates; expected ", expected_case_reps)
  }
  if (length(valid_reps) == 0) stop("No validated complete case study replicates for ", machine_name)

  valid <- dat %>% filter(replicate %in% valid_reps) %>%
    mutate(library = factor(library, levels = names(library_colors)))

  # Runtime: four panels with independent y-axis scales.
  summ <- valid %>% group_by(library, stage) %>%
    summarise(mean = mean(seconds), sd = sd(seconds), se = sd / sqrt(n()),
              n = n(), .groups = "drop") %>%
    mutate(stage = factor(stage, levels = case_stages, labels = case_labels))

  p_case_time <- ggplot(summ, aes(x = library, y = mean, fill = library)) +
    geom_col(width = 0.85) +
    geom_errorbar(aes(ymin = pmax(0, mean - se), ymax = mean + se),
                  width = 0.2, linewidth = 0.8) +
    facet_wrap(~stage, scales = "free_y", nrow = 1) +
    scale_fill_manual(values = library_colors) +
    scale_y_continuous(breaks = scales::breaks_pretty(n = 5),
                       expand = expansion(mult = c(0, 0.10))) +
    labs(x = NULL, y = "Run Time (s)") + case_theme
  save_plot(p_case_time, paste0("case_study_time_", machine_name), 12, 4.5)
  write.csv(summ, file.path(figure_dir, paste0("case_study_time_summary_", machine_name, ".csv")), row.names = FALSE)

  # Memory: baseline and stage-end RSS, followed by overall peak RSS.
  # The total row repeats the last stage's peak; do NOT sum peak memory.
  mem <- bind_rows(
    valid %>% filter(stage == "total") %>%
      transmute(replicate, library, checkpoint = "Baseline", memory = baseline_rss_gib),
    valid %>% filter(stage != "total") %>%
      transmute(replicate, library, checkpoint = stage, memory = end_rss_gib),
    valid %>% filter(stage == "total") %>%
      transmute(replicate, library, checkpoint = "Overall peak", memory = peak_rss_gib)
  ) %>%
    mutate(checkpoint = factor(checkpoint,
      levels = c("Baseline", case_stages[1:3], "Overall peak"),
      labels = c("Baseline\nRSS", "Input Prep\nEnd RSS", "Monthly Delta\nEnd RSS",
                 "Final Estimate\nEnd RSS", "Overall\nPeak RSS")))

  mem_summ <- mem %>% group_by(library, checkpoint) %>%
    summarise(mean = mean(memory), sd = sd(memory), se = sd / sqrt(n()),
              n = n(), .groups = "drop")
  p_case_memory <- ggplot(mem_summ, aes(x = library, y = mean, fill = library)) +
    geom_col(width = 0.85) +
    geom_errorbar(aes(ymin = pmax(0, mean - se), ymax = mean + se),
                  width = 0.2, linewidth = 0.8) +
    facet_wrap(~checkpoint, nrow = 1) +
    scale_fill_manual(values = library_colors) +
    scale_y_continuous(breaks = scales::breaks_pretty(n = 5),
                       expand = expansion(mult = c(0, 0.10))) +
    labs(x = NULL, y = "Process Memory (GiB)") + case_theme
  save_plot(p_case_memory, paste0("case_study_memory_", machine_name), 14, 4.5)
  write.csv(mem_summ, file.path(figure_dir, paste0("case_study_memory_summary_", machine_name, ".csv")), row.names = FALSE)

  # Report cumulative peak at each stage and baseline-adjusted peak for the text.
  # Values are lifetime high-water marks, not stage-specific allocations.
  peak_summ <- valid %>% group_by(library, stage) %>%
    summarise(mean_seconds = mean(seconds), sd_seconds = sd(seconds),
              mean_baseline_gib = mean(baseline_rss_gib),
              mean_end_gib = mean(end_rss_gib),
              mean_peak_gib = mean(peak_rss_gib), sd_peak_gib = sd(peak_rss_gib),
              mean_extra_gib = mean(peak_minus_baseline_gib),
              mean_pre_run_peak_gib = mean(pre_run_peak_rss_gib),
              n = n(), .groups = "drop")
  print(peak_summ, n = Inf)
  write.csv(peak_summ, file.path(figure_dir, paste0("case_study_peak_summary_", machine_name, ".csv")), row.names = FALSE)

  # Numerical agreement table: include every comparison, even mismatches.
  # Error statistics summarize comparable finite cells only; retain NA on failure.
  accuracy_summ <- accuracy %>% group_by(library, reference) %>%
    summarise(comparisons = n(), matches = sum(validation == "match", na.rm = TRUE),
              valid_cells = sum(n_valid), exact_cells = sum(n_exact),
              within_tolerance_cells = sum(n_within_tolerance),
              pct_exact = ifelse(valid_cells > 0, 100 * exact_cells / valid_cells, NA_real_),
              pct_within_tolerance = ifelse(valid_cells > 0, 100 * within_tolerance_cells / valid_cells, NA_real_),
              mean_mae = mean(mae),
              pooled_rmse = ifelse(valid_cells > 0, sqrt(sum(n_valid * rmse^2) / valid_cells), NA_real_),
              max_abs_error = max(max_abs_error),
              mean_signed_error = mean(mean_signed_error),
              missing_mismatches = sum(n_missing_mismatch),
              infinite_cells = sum(n_infinite),
              shape_matches = sum(tolower(as.character(shape_match)) == "true", na.rm = TRUE),
              latitude_matches = sum(tolower(as.character(latitude_match)) == "true", na.rm = TRUE),
              longitude_matches = sum(tolower(as.character(longitude_match)) == "true", na.rm = TRUE),
              time_matches = sum(tolower(as.character(time_match)) == "true", na.rm = TRUE),
              crs_matches = sum(tolower(as.character(crs_match)) == "true", na.rm = TRUE),
              .groups = "drop")
  print(accuracy_summ, width = Inf)
  write.csv(accuracy_summ, file.path(figure_dir, paste0("case_study_accuracy_summary_", machine_name, ".csv")), row.names = FALSE)
}

#################################################################
# RESOLUTION SWEEP: MAC STUDIO ONLY

# Inspect failed, skipped or numerically inequivalent trials before plotting.
dat <- read.csv(sweep_file, stringsAsFactors = FALSE)
stopifnot(nrow(dat) > 0, all(dat$machine == "mac_studio"),
          !anyDuplicated(dat[c("replicate", "group", "algorithm", "pixel_size", "library")]))
print(dat %>% count(status, validation))

# Only plot performance for complete, validated three-library comparisons.
valid_sweep <- dat %>% group_by(machine, replicate, group, algorithm, pixel_size) %>%
  filter(n() == 3, setequal(library, names(library_colors)),
         all(status == "ok" & tolower(as.character(all_match)) == "true")) %>%
  ungroup()

summ <- valid_sweep %>%
  mutate(group = factor(group, levels = c("1", "5", "native")),
         algorithm = factor(algorithm, levels = c("average", "lanczos", "near")),
         library = factor(library, levels = names(library_colors))) %>%
  group_by(machine, library, algorithm, group, pixel_size) %>%
  summarise(mean_time = mean(seconds), sd_time = sd(seconds), se_time = sd_time / sqrt(n()),
            mean_memory = mean(peak_rss_gib), sd_memory = sd(peak_rss_gib), se_memory = sd_memory / sqrt(n()),
            mean_extra_memory = mean(peak_minus_baseline_gib), sd_extra_memory = sd(peak_minus_baseline_gib),
            se_extra_memory = sd_extra_memory / sqrt(n()), n = n(), .groups = "drop")

if (nrow(summ) == 0) stop("No complete, validated three-library comparisons to plot.")
if (any(summ$n != expected_sweep_reps)) warning("Some sweep conditions have unexpected replicate counts.")
write.csv(summ, file.path(figure_dir, "resolution_sweep_summary_mac_studio.csv"), row.names = FALSE)

base_plot <- ggplot(summ, aes(x = pixel_size, color = group, group = group)) +
  facet_grid(algorithm ~ library) +
  scale_x_log10() +
  scale_color_manual(values = c("1" = "#F8766D", "5" = "#00BA38", "native" = "#619CFF")) +
  labs(x = "Pixel Size (degrees)", color = "Group:") +
  theme_bw(base_size = 13) +
  theme(legend.position = "top",
        axis.text.x = element_text(angle = 45, hjust = 1),
        strip.background = element_blank(),
        panel.grid.minor = element_blank())

# Runtime figure (log-scale runtime and pixel size)
p_time <- base_plot +
  geom_line(aes(y = mean_time), linewidth = 0.8) +
  geom_point(aes(y = mean_time), size = 1.5) +
  scale_y_log10() +
  labs(y = "Run Time (s)")

# Peak process memory (absolute RSS, not total system memory)
p_memory <- base_plot +
  geom_line(aes(y = mean_memory), linewidth = 0.8) +
  geom_point(aes(y = mean_memory), size = 1.5) +
  labs(y = "Peak Process Memory (GiB)")

# Additional peak RSS above baseline, not a direct measure of allocations.
p_extra <- base_plot +
  geom_line(aes(y = mean_extra_memory), linewidth = 0.8) +
  geom_point(aes(y = mean_extra_memory), size = 1.5) +
  labs(y = "Peak RSS Above Baseline (GiB)")

save_plot(p_time, "resolution_sweep_time_mac_studio", 10, 8)
save_plot(p_memory, "resolution_sweep_memory_mac_studio", 10, 8)
save_plot(p_extra, "resolution_sweep_extra_memory_mac_studio", 10, 8)

# Numerical agreement: do not filter out failed or unmatched trials.
# The denominator is all recorded trials, not just successful comparisons.
equiv <- dat %>% filter(library != "GDAL") %>%
  group_by(library, group, algorithm, pixel_size) %>%
  summarise(matches = sum(status == "ok" & validation == "match", na.rm = TRUE),
            mismatches = sum(status == "ok" & validation == "mismatch", na.rm = TRUE),
            trials = n(), checked = matches + mismatches,
            agreement = ifelse(checked > 0, 100 * matches / checked, NA_real_),
            .groups = "drop") %>%
  mutate(group = factor(group, levels = c("1", "5", "native"),
                        labels = c("Base 1", "Base 5", "Native")),
         library = factor(library, levels = c("Spacetime", "Rasterio")),
         algorithm = factor(algorithm, levels = c("near", "lanczos", "average")),
         pixel_label = factor(sprintf("%.5g", pixel_size),
           levels = unique(sprintf("%.5g", sort(unique(pixel_size))))),
         # Fill encodes the fraction of recorded trials that passed, including untested trials.
         pass_pct = 100 * matches / trials,
         label = ifelse(checked == 0, "N/A", paste0(matches, "/", trials)),
         fill_pct = ifelse(checked == 0, NA_real_, pass_pct))

p_equiv <- ggplot(equiv, aes(x = pixel_label, y = algorithm, fill = fill_pct)) +
  geom_tile(color = "white", linewidth = 0.8) +
  geom_text(aes(label = label), size = 3.6, color = "black") +
  facet_grid(library ~ group, scales = "free_x", space = "free_x") +
  scale_fill_gradient2(low = "#B94D4D", mid = "#E6D9A2", high = "#42966B",
                       midpoint = 50, limits = c(0, 100), na.value = "grey85") +
  labs(x = "Pixel Size (degrees)", y = "Resampling Algorithm", fill = "Passed trials (%)") +
  theme_classic(base_size = 14) +
  theme(legend.position = "top", axis.text.x = element_text(angle = 45, hjust = 1),
        strip.background = element_blank(), panel.spacing = unit(0.5, "lines"))

save_plot(p_equiv, "resolution_sweep_agreement_mac_studio", 12, 5.5)
write.csv(equiv, file.path(figure_dir, "resolution_sweep_agreement_summary_mac_studio.csv"), row.names = FALSE)
print(equiv %>% group_by(library) %>%
        summarise(matches = sum(matches), checked = sum(checked), trials = sum(trials), .groups = "drop"))
