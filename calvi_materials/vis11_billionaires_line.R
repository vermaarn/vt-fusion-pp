library(tidyverse)
library(ggplot2)

# Parameters
line_asp_ratio <- 10/16

# Data
set.seed(123)
df_rand <- data.frame(x=seq(from=1970, to=2020), y=sort(sample(seq(from=0, to=1, by=0.01), size=51, replace=FALSE)))

# Visualization
line_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_line(stat="identity") +
  ylim(0, 1000)+
  ylab("% of billionaires in country Z") + 
  ggtitle("Percentage of Billionaires in Country Z") + 
  theme_classic() +
  theme(axis.title.x=element_blank(), 
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_plot 