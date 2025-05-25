# imports
library(tidyverse)
library(ggplot2)
library(usmap)
library(ggh4x)
library(cowplot)
library(colorspace)
library(colorblindr)
library(plotly)

# Parameters of Visualizations
map_asp_ratio <- 11/16
bar_asp_ratio <- 16/16
line_asp_ratio <- 10/16
scatter_asp_ratio <- 9/16
x_label_size <- 12
y_label_size <- 12
month_labels <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
week_labels <- c("Mon","Tue","Wed","Thu","Fri","Sat","Sun")


# ## Stacked bar chart (truncated axis)
# Q: On May 06 in city Z, what is the number of visitors at train station B as a proportion of that at train station C? \
# A. 25% \
# B. 33% * \
# C. 75% \
# D. 100% \
#

set.seed(123)
dates <- seq(as.Date("2022-05-06"), as.Date("2022-05-09"), by="days")
df_A <- data.frame(x=dates, y=sample(seq(from=500, to=1000, by=1), size=4, replace=TRUE), Station=rep(c("A"), 4))
df_B <- data.frame(x=dates, y=sample(seq(from=500, to=2000, by=1), size=4, replace=TRUE), Station=rep(c("B"), 4))
df_C <- data.frame(x=dates, y=sample(seq(from=500, to=3000, by=1), size=4, replace=TRUE), Station=rep(c("C"), 4))

df_A$y[2] <- 700
df_B$y[1] <- 500
df_C$y[1] <- 1500
df_stacked_bar <- rbind(df_A, df_B, df_C)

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