import numpy as np
import soundfile as sf

from pynktrombone.voc import Voc
from scripts.reality import Sound

CHUNK = 512
# samplerate = 48000
SAMPLE_RATE = 8000


class Mouth:
    """
    A wrapper for the Voc class that generates sound files
    from Pink Trombone parameters.
    """
    def __init__(self, sample_rate=SAMPLE_RATE):
        self.sample_rate = sample_rate
        self.vocal = Voc(self.sample_rate)

    def speak(self, save_path, trachea=0.5, epiglottis=0.5,
              velum=0.5, tongue_index=1, tongue_diameter=0.5,
              lips=0.5, glottis_enable=True, glottis_frequency=300,
              tenseness=0.6, tract_size=1, duration=1) -> Sound:
        """
        Generate a sound file from Pink Trombone parameters.
        """

        output = []
        while len(output)*CHUNK < self.sample_rate * duration:
            self.vocal.set_tract_parameters(
                trachea=trachea,
                epiglottis=epiglottis,
                velum=velum,
                tongue_index=tongue_index,
                tongue_diameter=tongue_diameter,
                lips=lips
            )
            self.vocal.set_glottis_parameters(
                enable=glottis_enable,
                frequency=glottis_frequency
            )
            self.vocal.tenseness = tenseness
            self.vocal.tract_size = tract_size
 
            out = [self.vocal.compute()]
            while self.vocal.counter != 0:
                out.append(self.vocal.compute())
            output.append(out)

        sf.write(save_path, np.concatenate(output), self.sample_rate)
        return Sound(save_path, 1.0, self.sample_rate)