library(tidyverse)
library(ggplot2)

# Data
df_rand<-data.frame(x=seq(from=2000, to=2020), y=seq(85, 30, length.out=21))

bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="steelblue", color="black") +
  scale_x_reverse()+
  ylab("Number of Bookstores") + 
  ggtitle("Number of Bookstores in City Z") + 
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )

bar_plot 