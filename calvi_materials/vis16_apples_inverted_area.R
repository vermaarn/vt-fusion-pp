library(tidyverse)
library(ggplot2)

# Data
df_inverted_area <- data.frame(x=as.Date('2022-01-10') + 0:4, y=c(1000, 800, 600, 400, 200))

inverted_area_chart <- ggplot(data=df_inverted_area, aes(x=x, y=y)) +
  geom_area(stat = "identity", fill="aquamarine4") +
  geom_line() +
  scale_y_reverse() +
  coord_cartesian(ylim=c(1100, 0), expand = FALSE) +
  ylab("Total Number of Apples") +
  ggtitle("Total Number of Apples Harvested per Day in Farm X") +
  theme_classic() + 
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = 10/16)

inverted_area_chart 