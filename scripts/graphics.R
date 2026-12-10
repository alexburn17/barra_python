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

# set directory
setwd("/Users/pburnham/Documents/GitHub/barra_python/")
#MainStates <- map_data("state")

# read in data
data <- read.table("test_paramSweep.csv", header=T, sep = ",", stringsAsFactors = FALSE)
data$EPSG <- as.character(data$EPSG) # make a char variable
pre <- read.table("preScale.csv", header=T, sep = ",", stringsAsFactors = FALSE)
future <- read.table("future_est.csv", header=T, sep = ",", stringsAsFactors = FALSE)
cropped <- read.table("cropped.csv", header=T, sep = ",", stringsAsFactors = FALSE)
delta <- read.table("delta.csv", header=T, sep = ",", stringsAsFactors = FALSE)
mem <- read.table("mem.csv", header=T, sep = ",", stringsAsFactors = FALSE)
memUse <- read.table("mem1.csv", header=T, sep = ",", stringsAsFactors = FALSE)
memReps <- read.table("memReps.csv", header=T, sep = ",", stringsAsFactors = FALSE)
times <- read.table("pythonTimes2.csv", header=T, sep = ",", stringsAsFactors = FALSE)
dat <- read.table("sweepMag.csv", header=T, sep = ",", stringsAsFactors = FALSE)










pre$value <- pre$value*.1-273.15
future$value <- future$value*.1-273.15
cropped$value <- cropped$value*.1-273.15
delta$value <- delta$value*.1-273.15

cropped <- cropped[cropped$time=="2040-01-31",]
future <- future[future$time=="2019-01-01",]
delta <- delta[delta$time=="2040-01-31",]






w <- ggplot() + 
  geom_tile(data=pre, aes(x=lon,y=lat,fill=value)) +
  scale_fill_viridis() +
  theme_minimal(base_size = 22) +
  labs(x=NULL, y="Latitude", fill="t_max (c)")
 

c <- ggplot() + 
  geom_tile(data=cropped, aes(x=lon,y=lat,fill=value)) +
  scale_fill_viridis() +
  theme_minimal(base_size = 22) +
  labs(x="", y="Latitude", fill="t_max (c)")

f <- ggplot() + 
  geom_tile(data=future, aes(x=lon,y=lat,fill=value)) +
  scale_fill_viridis() +
  theme_minimal(base_size = 22) +
  labs(x="Longitude", y="", fill="t_max (c)")

d <- ggplot() + 
  geom_tile(data=delta, aes(x=lon,y=lat,fill=value)) +
  scale_fill_viridis() +
  theme_minimal(base_size = 22) +
  labs(x="", y="", fill="t_max (c)")



get_legend<-function(myggplot){
  tmp <- ggplot_gtable(ggplot_build(myggplot))
  leg <- which(sapply(tmp$grobs, function(x) x$name) == "guide-box")
  legend <- tmp$grobs[[leg]]
  return(legend)
}

legend <- get_legend(w)
legend_c <- get_legend(c)


grid.arrange(
  grobs = list(w + theme(legend.position="none"),
               legend,
               c + theme(legend.position="none"),
               f + theme(legend.position="none"),
               d + theme(legend.position="none"),
               legend_c),
  layout_matrix = rbind(c(1, 1, 1, 2),
                        c(3, 4, 5, 6)),
  widths = c(2,2,2,1)
)





# plot param sweep
ggplot(data, aes(x=PIXEL, y=SECONDS, group=ALGORITHM)) +
summary <- data %>% # operate on the dataframe (ds_2021) and assign to new object (pltN)
  dplyr::group_by(EPSG, ALGORITHM, PIXEL, PROGRAM, MAG, ORDER) %>% # pick variables to group by
  dplyr::summarise(
    
    SECONDS = mean(SECONDS, na.rm=T), # mean
    RAM = mean(RAM, na.rm=T), # mean
    
  ) 

summary <- summary[!summary$MAG == "",]

sum2 <- summary[summary$EPSG==4326,]

# plot param sweep
ggplot(sum2, aes(x=as.factor(round(PIXEL, digits = 4)), y=SECONDS, group=MAG)) +
  geom_line(aes(color=MAG), size=2)+
  geom_point(aes(color=MAG), size = .1)+
  theme_minimal(base_size = 17) +
  theme(legend.position="top", 
        legend.key.width=unit(.3, "in")) +
  scale_y_continuous(trans='log10') +
  labs(y="Run Time (s)", x="Pixel Size (degrees)", color="Group:") +
  theme(axis.text.x = element_text(angle = 45, vjust = 1, hjust=1)) +
  facet_grid(vars(ALGORITHM), vars(PROGRAM)) 


# plot param sweep
ggplot(sum2, aes(x=as.factor(round(PIXEL, digits = 4)), y=RAM, group=MAG)) +
  geom_line(aes(color=MAG), size=2)+
  geom_point(aes(color=MAG), size = .1)+
  theme_minimal(base_size = 17) +
  theme(legend.position="top", 
        legend.key.width=unit(.3, "in")) +
  scale_y_continuous(trans='log10') +
  labs(y="Memory Use (GB)", x="Pixel Size (degrees)", color="Group:") +
  theme(axis.text.x = element_text(angle = 45, vjust = 1, hjust=1)) +
  facet_grid(vars(ALGORITHM), vars(PROGRAM)) 


# plot param sweep
ggplot(summary, aes(x=PIXEL, y=SECONDS, group=ALGORITHM)) +

  geom_line(aes(color=ALGORITHM), size=2)+
  geom_point(aes(color=ALGORITHM), size = .1)+
  theme_minimal(base_size = 17) +
  facet_wrap(~ EPSG) +
  theme(legend.position="top", 
        legend.key.width=unit(.3, "in")) +
  scale_y_continuous(trans='log10') +
  labs(y="Run Time (s)", x="Pixel Size (degrees)", color="Algorithm:")
  






# plot param sweep
ggplot(mem, aes(x=PIXEL, y=SECONDS, group=MEM)) +
  geom_line(aes(color=MEM), size=2)+
  geom_point(aes(color=MEM), size = .1)+
  theme_minimal(base_size = 17) +
  theme(legend.position="top", 
        legend.key.width=unit(.3, "in")) +
  scale_y_continuous(trans='log10') +
  labs(y="Run Time (s)", x="Pixel Size (degrees)", color="In Memory:")


ggplot(memReps, aes(x=PIXEL, y=RAM)) +
  geom_point() +
  theme_minimal(base_size = 17) +
  labs(y="Available Memory (mb)", x="Pixel Size (degrees)") +
  geom_smooth(se=T)

##############################################################################

library(tidyr)
timesLong <- times %>% 
  pivot_longer(
    cols = "Spacetime":"Rasterio", 
    names_to = "library",
    values_to = "time"
  )


summary <- timesLong %>% # operate on the dataframe (ds_2021) and assign to new object (pltN)
  dplyr::group_by(library) %>% # pick variables to group by
  dplyr::summarise(
    
    mean = mean(time, na.rm=T), # mean
    sd = sd(time, na.rm=T)
    
  ) 



ggplot(summary) +
  geom_bar( aes(x=library, y=mean), stat="identity", fill="deepskyblue") +
  geom_errorbar( aes(x=library, y=mean, ymin=mean-sd, ymax=mean+sd), width=0.2, colour="black", size=1) +
  theme_classic(base_size = 20) +
  ylab("Run Time (s)") + # y axis label
  xlab("Library") +# x axis label
  scale_y_continuous(
    sec.axis = sec_axis(~.*1, name="Lines of Code")
  ) +
  expand_limits(y = c(0, 75)) +
  geom_point(aes(x=c(1,2,3), y=c(72, 64, 13)),colour="deeppink4", shape = 18, size = 10) +
  theme( axis.line.y.right = element_line(color = "deeppink4"), 
         axis.ticks.y.right = element_line(color = "deeppink4"),
         axis.text.y.right = element_text(color = "deeppink4"),
         axis.title.y.right = element_text(colour = "deeppink4"))
  
  


# plot param sweep

ggplot(sum2, aes(x=as.factor(round(PIXEL, digits = 4)), y=SECONDS, group=MAG)) +
  geom_line(aes(color=MAG), size=2)+
  geom_point(aes(color=MAG), size = .1)+
  theme_minimal(base_size = 17) +
  theme(legend.position="top", 
        legend.key.width=unit(.3, "in")) +
  scale_y_continuous(trans='log10') +
  labs(y="Run Time (s)", x="Pixel Size (degrees)", color="Group:") +
  theme(axis.text.x = element_text(angle = 45, vjust = 1, hjust=1)) +
  facet_grid(vars(ALGORITHM), vars(PROGRAM)) 


# plot param sweep
ggplot(dat, aes(x=as.factor(round(PIXEL, digits = 4)), y=RAM, group=MAG)) +
  geom_line(aes(color=MAG), size=2)+
  geom_point(aes(color=MAG), size = .1)+
  theme_minimal(base_size = 17) +
  theme(legend.position="top", 
        legend.key.width=unit(.3, "in")) +
  labs(y="Memory (gb)", x="Pixel Size (degrees)", color="Group:") +
  theme(axis.text.x = element_text(angle = 45, vjust = 1, hjust=1)) +
  facet_grid(vars(ALGORITHM), vars(EPSG))




# plot param sweep
ggplot(dat, aes(x=ORDER, y=SECONDS, group=MAG)) +
  geom_line(aes(color=MAG), size=2)+
  geom_point(aes(color=MAG), size = .1)+
  theme_minimal(base_size = 17) +
  theme(legend.position="top", 
        legend.key.width=unit(.3, "in")) +
  scale_y_continuous(trans='log10') +
  labs(y="Run Time (s)", x="Pixel Size (order of magnitude)", color="Group:") +
  theme(axis.text.x = element_text(angle = 45, vjust = 1, hjust=1)) +
  facet_grid(vars(ALGORITHM), vars(EPSG)) 

# plot param sweep
ggplot(dat, aes(x=ORDER, y=RAM, group=MAG)) +
  geom_line(aes(color=MAG), size=2)+
  geom_point(aes(color=MAG), size = .1)+
  theme_minimal(base_size = 17) +
  theme(legend.position="top", 
        legend.key.width=unit(.3, "in")) +
  labs(y="Memory (gb)", x="Pixel Size (order of magnitude)", color="Group:") +
  theme(axis.text.x = element_text(angle = 45, vjust = 1, hjust=1)) +
  facet_grid(vars(ALGORITHM), vars(EPSG)) 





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

