library(tidyverse)
library(ggplot2)
library(maps)

# Create the map data
df_map <- map_data("world")

# Create the map visualization
map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.05, color="black") +
  ggtitle("Geographic Distribution of Plant Species Y") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=-100, y=40, label="A", size=3, fontface="bold") +
  annotate("label", x=100, y=60, label="B", size=3, fontface="bold") +
  annotate("label", x=-50, y=-10, label="C", size=3, fontface="bold") +
  annotate("label", x=135, y=-25, label="D", size=3, fontface="bold") +
  annotate("label", x=90, y=-77, label="E", size=3, fontface="bold", fill="white") +
  scale_fill_manual(name="Prevalence of Y", 
                   breaks=c("High", "Intermediate", "Low", "Very Low"), 
                   values=c("#d7301f", "#fdcc8a", "#fef0d9", "#fc8d59"))

# Save the plot
ggsave("item12.png", map, width=10, height=6) 