library(tidyverse)
library(ggplot2)

# Data
df_rand<-data.frame(x=seq(from=1960, to=1980), y=seq(2000, 1000, length.out=21))

bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="olivedrab", color="black") +
  scale_x_reverse()+
  ylab("Number of Trees Planted") + 
  xlab("") +
  ggtitle("Number of Trees Planted Annually in Town Z") + 
  theme_classic() +
  theme(
        axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("segment", x=1961, xend=1979, y=-200, yend=-200, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(ylim=c(0, 2000), expand = FALSE, clip="off")

bar_plot 