library(tidyverse)
library(ggplot2)

# Create the bar plot
bar_plot <- ggplot(data=df_bar, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="steelblue",
    color="black"
  ) +
  ylab("Rainfall (mm)") +
  ggtitle("Rainfall per Day") +
  scale_x_discrete(labels = x_date_labels) +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(
    axis.title.x = element_blank(),
    axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  )

# Save the plot
ggsave("item13.png", bar_plot, width=10, height=6) 