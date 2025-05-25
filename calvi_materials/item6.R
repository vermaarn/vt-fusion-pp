library(tidyverse)
library(ggplot2)

# Define parameters
line_aspect_ratio <- 1.5

# Create data frame
data <- data.frame(
  year = seq(1970, 2020, by = 1),
  percentage = seq(2, 22, by = 0.4)
)

# Create visualization
ggplot(data, aes(x = year, y = percentage)) +
  geom_line(size = 1) +
  geom_point(size = 2) +
  labs(
    title = "Bacteria Z Line Chart",
    x = "Year",
    y = "Percentage (%)"
  ) +
  theme_classic() +
  theme(
    aspect.ratio = line_aspect_ratio,
    plot.title = element_text(hjust = 0.5, size = 14, face = "bold"),
    axis.title = element_text(size = 12),
    axis.text = element_text(size = 10),
    plot.margin = margin(t = 20, r = 20, b = 20, l = 20)
  ) +
  scale_x_continuous(breaks = seq(1970, 2020, by = 10)) +
  scale_y_continuous(limits = c(0, 25), breaks = seq(0, 25, by = 5)) +
  annotate("text", x = 1995, y = 12, label = "Bacteria Z", size = 4) 