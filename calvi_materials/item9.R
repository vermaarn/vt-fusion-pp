library(tidyverse)
library(ggplot2)

# Read the data
df <- read.csv("item9.csv")

# Create the scatter plot
scatter_plot <- ggplot(df, aes(x=x, y=y)) +
  geom_point() +
  ylim(0, 1500) +
  scale_y_reverse() +
  theme_classic() + 
  xlab("Sunlight Exposure (hours)") +
  ylab("Growth (mm)") +
  ggtitle("Hours of Sunlight per Month vs. Growth for Plant Species P") +
  theme(
    axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
    axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
    aspect.ratio = 9/16
  ) +
  annotate("segment", x=-50, xend=-50, y=100, yend=1280, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(xlim=c(0, 350), clip="off")

# Save the plot
ggsave("item9.png", scatter_plot, width=10, height=6) 