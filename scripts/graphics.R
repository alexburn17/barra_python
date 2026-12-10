library(plyr)
library(ggplot2)
library(dplyr)
library(lme4)
library(car)
library(scales)
library(ggplot2)
library(viridis)
library(cowplot)
library(maps)
library(sf)
library(gridExtra)
library(tidyverse)
# set directory
setwd("/Users/pburnham/Documents/GitHub/barra_python/")



#################################################################
# NEW


# MACBOOK SPEED COMPARISONS
mb_compare <- read.table("macbook_comparison/december_macbook.csv", header=T, sep = ",", stringsAsFactors = FALSE)


# summarize run times
summ <- mb_compare %>%
  group_by(library, stage) %>%
  summarise(
    mean = mean(seconds),
    se = sd(seconds) / sqrt(n()),
    .groups = "drop"
  )

# order timing intervals
summ$stage <- factor(
  summ$stage,
  levels = c("input_prep", "monthly_delta",
             "final_estimate_write", "total"),
  labels = c("Input\nPreparation", "Monthly\nDelta",
             "Final Estimate\n& Write", "Total")
)



# plot speed of case study for three libraries for the macbook data
ggplot(summ, aes(x = library, y = mean, fill = library)) +
  geom_col(width = 0.85) +
  geom_errorbar(
    aes(ymin = mean - se, ymax = mean + se),
    width = 0.2,
    linewidth = 0.8
  ) +
  facet_wrap(~stage, scales = "free_y", nrow = 1) +
  scale_fill_manual(values = c(
    "GDAL" = "#00BCEB",
    "Rasterio" = "#910052",
    "Spacetime" = "#42966B"
  )) +
  labs(x = NULL, y = "Run Time (s)") +
  theme_classic(base_size = 18) +
  theme(
    legend.position = "none",
    axis.text.x = element_text(angle = 45, hjust = 1),
    strip.background = element_blank(),
    strip.text = element_text(size = 14),
    axis.line = element_line(linewidth = 0.8)
  ) +
  scale_y_continuous(
    breaks = scales::breaks_pretty(n = 5),
    expand = expansion(mult = c(0, 0.10))
  ) 



# MAC STUDIO SPEED COMPARISONS

stud_compare <- read.table("macstudio_comparison/decemberTest_studio.csv", header=T, sep = ",", stringsAsFactors = FALSE)


# summarize run times
summ1 <- stud_compare %>%
  group_by(library, stage) %>%
  summarise(
    mean = mean(seconds),
    se = sd(seconds) / sqrt(n()),
    .groups = "drop"
  )

# order timing intervals
summ1$stage <- factor(
  summ1$stage,
  levels = c("input_prep", "monthly_delta",
             "final_estimate_write", "total"),
  labels = c("Input\nPreparation", "Monthly\nDelta",
             "Final Estimate\n& Write", "Total")
)



# plot speed of case study for three libraries for the macbook data
ggplot(summ1, aes(x = library, y = mean, fill = library)) +
  geom_col(width = 0.85) +
  geom_errorbar(
    aes(ymin = mean - se, ymax = mean + se),
    width = 0.2,
    linewidth = 0.8
  ) +
  facet_wrap(~stage, scales = "free_y", nrow = 1) +
  scale_fill_manual(values = c(
    "GDAL" = "#00BCEB",
    "Rasterio" = "#910052",
    "Spacetime" = "#42966B"
  )) +
  labs(x = NULL, y = "Run Time (s)") +
  theme_classic(base_size = 18) +
  theme(
    legend.position = "none",
    axis.text.x = element_text(angle = 45, hjust = 1),
    strip.background = element_blank(),
    strip.text = element_text(size = 14),
    axis.line = element_line(linewidth = 0.8)
  ) +
  scale_y_continuous(
    breaks = scales::breaks_pretty(n = 5),
    expand = expansion(mult = c(0, 0.10))
  ) 





# Change to the CSV generated on the machine being plotted.
dat <- read.csv("resolution_sweep_macstudio_3libraries.csv")

# Inspect failed, skipped or numerically inequivalent trials before plotting.
print(dat %>% count(status, validation))

summ <- dat %>%
  filter(status == "ok", tolower(as.character(all_match)) == "true") %>%
  mutate(
    group = factor(group, levels = c("1", "5", "native")),
    algorithm = factor(algorithm, levels = c("average", "lanczos", "near")),
    library = factor(library, levels = c("GDAL", "Rasterio", "Spacetime"))
  ) %>%
  group_by(machine, library, algorithm, group, pixel_size) %>%
  summarise(
    mean_time = mean(seconds),
    se_time = sd(seconds) / sqrt(n()),
    mean_memory = mean(peak_rss_gib),
    mean_extra_memory = mean(peak_minus_baseline_gib),
    se_memory = sd(peak_rss_gib) / sqrt(n()),
    n = n(),
    .groups = "drop"
  )

# Keep machines separate; run this script once per machine-specific CSV.
if (nrow(summ) == 0) stop("No complete, validated three-library comparisons to plot.")
stopifnot(n_distinct(summ$machine) == 1)

base_plot <- ggplot(summ, aes(x = pixel_size, color = group, group = group)) +
  facet_grid(algorithm ~ library) +
  scale_x_log10() +
  scale_color_manual(values = c("1" = "#F8766D", "5" = "#00BA38", "native" = "#619CFF")) +
  labs(x = "Pixel Size (degrees)", color = "Group:") +
  theme_bw(base_size = 13) +
  theme(
    legend.position = "top",
    axis.text.x = element_text(angle = 45, hjust = 1),
    strip.background = element_blank(),
    panel.grid.minor = element_blank()
  )

# Runtime figure
p_time <- base_plot +
  geom_line(aes(y = mean_time), linewidth = 0.8) +
  geom_point(aes(y = mean_time), size = 1.5) +
  scale_y_log10() +
  labs(y = "Run Time (s)")

# Peak process memory figure (absolute resident set size, not system memory)
p_memory <- base_plot +
  geom_line(aes(y = mean_memory), linewidth = 0.8) +
  geom_point(aes(y = mean_memory), size = 1.5) +
  labs(y = "Peak Process Memory (GiB)")

# Additional peak RSS above baseline; not a direct measure of allocations.
p_extra <- base_plot +
  geom_line(aes(y = mean_extra_memory), linewidth = 0.8) +
  geom_point(aes(y = mean_extra_memory), size = 1.5) +
  labs(y = "Peak RSS Above Baseline (GiB)")

p_time
p_memory
p_extra
