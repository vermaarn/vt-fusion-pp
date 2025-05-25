library(tidyverse)
library(ggplot2)

# Parameters
line_asp_ratio <- 10/16

# Data
set.seed(123)
df_rand <- data.frame(x = 1970:2020, y= rnorm(51,0:51/25+2, 0.2))

# Visualization
line_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_line(stat="identity") +
  ylim(0, 100)+
  ylab("% of bacteria Z detected") + 
  ggtitle("Percentage of Bacteria Z Detected in Population") + 
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_plot 