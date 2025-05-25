library(tidyverse)
library(ggplot2)
library(ggh4x)

# Parameters
bar_asp_ratio <- 16/16

# Data
dates <- seq(as.Date("2022-05-06"), as.Date("2022-05-09"), by="days")
df_A <- data.frame(x=dates, y=c(700, 700, 700, 700), Station=rep(c("A"), 4))
df_B <- data.frame(x=dates, y=c(500, 500, 500, 500), Station=rep(c("B"), 4))
df_C <- data.frame(x=dates, y=c(1500, 1500, 1500, 1500), Station=rep(c("C"), 4))

df_stacked_bar <- rbind(df_A, df_B, df_C)

# Visualization
stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Station)) +
  geom_bar(position="stack", stat = "identity", color = "black") +
  ylab("Number of Visitors") +
  ggtitle("Visitors at Three Train Stations in Four Days in City Z") +
  coord_cartesian(ylim=c(1000,4000), expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Train Stations", values=c("#2c7fb8", "#7fcdbb", "#edf8b1")) +
  annotate("label", x=as.Date("2022-05-06"), y = 2500, label="A", fontface="bold") +
  annotate("label", x=as.Date("2022-05-06"), y = 1750, label="B", fontface="bold") +
  annotate("label", x=as.Date("2022-05-06"), y = 1250, label="C", fontface="bold")

stacked_bar_chart 