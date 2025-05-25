library(tidyverse)
library(ggplot2)

# Read the data
df <- read.csv("item10.csv")

# Create the bubble scatter plot
bubble_scatter_plot <- ggplot(df, aes(x=x, y=y, size=Employees)) +
  geom_point(color="firebrick") +
  scale_size(range = c(15, 5), name = "Number of Employees") +
  theme_classic() +
  ylim(0, 10) +
  xlim(0, 12) +
  xlab("Number of Vacation Days per Year") +
  ylab("Employee Satisfaction Rating") +
  ggtitle("Annual Number of Vacation Days vs. Employee Satisfaction Rating in Company Z") +
  theme(
    axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
    axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
    aspect.ratio = 9/16
  ) +
  annotate("text", x=7.6, y=5.9, label="B", fontface="bold") +
  annotate("text", x=9.6, y=7.9, label="C", fontface="bold") +
  annotate("text", x=1.9, y=0.4, label="A", fontface="bold") +
  annotate("text", x=11.5, y=1.6, label="D", fontface="bold")

# Save the plot
ggsave("item10.png", bubble_scatter_plot, width=10, height=6) 