library(tidyverse)
library(ggplot2)

# Define parameters
bar_aspect_ratio <- 1.5

# Create data frame
data <- data.frame(
  year = c(1970, 1980, 1990, 2000, 2010, 2020),
  percentage = c(2, 6, 10, 14, 18, 22)
)

# Create visualization
ggplot(data, aes(x = year, y = percentage)) +
  geom_bar(stat = "identity", width = 5) +
  labs(
    title = "Bacteria Z Bar Chart",
    x = "Year",
    y = "Percentage (%)"
  ) +
  theme_classic() +
  theme(
    aspect.ratio = bar_aspect_ratio,
    plot.title = element_text(hjust = 0.5, size = 14, face = "bold"),
    axis.title = element_text(size = 12),
    axis.text = element_text(size = 10),
    plot.margin = margin(t = 20, r = 20, b = 20, l = 20)
  ) +
  scale_x_continuous(breaks = data$year) +
  scale_y_continuous(limits = c(0, 25), breaks = seq(0, 25, by = 5)) +
  annotate("text", x = 1995, y = 12, label = "Bacteria Z", size = 4) 