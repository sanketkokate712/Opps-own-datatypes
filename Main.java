// implement the concept of interface in java

interface Media {
    void play();
}

class Music implements Media {
    public void play() {
        System.out.println("playing song :abc");
    }
}

class Video implements Media {
    public void play() {
        System.out.println("playing movie :XYZ");
    }
}

public class Main {
    public static void main(String[] args) {
        Media myplayer;
        myplayer = new Music();
        myplayer.play();
        myplayer = new Video();
        myplayer.play();
    }
}