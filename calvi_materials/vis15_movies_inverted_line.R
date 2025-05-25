library(tidyverse)
library(ggplot2)

# Data
df_inverted_line <- data.frame(x=1991:2000, y=seq(20, 2, length.out=10))

inverted_line_chart <- ggplot(data=df_inverted_line, aes(x=x, y=y)) +
  geom_line(stat = "identity") +
  geom_point(size = 2) +
  scale_y_reverse()+
  scale_x_continuous(labels = 1991:2000, breaks = 1991:2000) +
  ylab("Number of New Movies Released") +
  ggtitle("Number of New Movies Released Annually in City X") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = 10/16,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("segment", x=1990, xend=1990, y=2, yend=18, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(xlim=c(1991, 2000), clip="off")

inverted_line_chart 