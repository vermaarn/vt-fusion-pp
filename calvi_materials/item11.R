library(tidyverse)
library(ggplot2)

# Read the data
df <- read.csv("item11.csv")

# Create the scatter plot
scatter_plot <- ggplot(df, aes(x=x, y=y)) +
  geom_point() +
  scale_y_reverse() +
  theme_classic() + 
  xlab("Weight (lbs)") +
  ylab("Survival Rate (%)") +
  ggtitle("Weight vs. Survival Rate for Species Z") +
  theme(
    axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
    axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
    aspect.ratio = 9/16
  )

# Save the plot
ggsave("item11.png", scatter_plot, width=10, height=6) 