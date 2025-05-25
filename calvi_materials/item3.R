library(tidyverse)
library(ggplot2)
library(ggh4x)

# Parameters
bar_asp_ratio <- 16/16

# Data
x_date_labels <- c("Aug 09", "Aug 10", "Aug 11", "Aug 12")
df2 <- data.frame(x=x_date_labels, y=c(16000, 16000, 20000, 20000))

# Create visualization
p <- ggplot(data=df2, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="firebrick4", color="black") + 
  coord_cartesian(xlim=c(1, 4), ylim = c(10000, 30000), expand=TRUE) +
  ylab("Tickets Sold") +
  ggtitle("Concert Tickets Sold over Four Days") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))) +
  annotate(geom = "segment", x = 0.4, xend = 0.45, y =  10000, yend = 9500, color = "black") +
  annotate(geom = "segment", x = 0.45, xend = 0.4, y =  9500, yend = 9000, color = "black")

p <- p + guides(y = guide_axis_truncated(trunc_lower = 10000, trunc_upper = 30000)) 