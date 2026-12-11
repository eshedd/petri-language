import numpy as np
import soundfile as sf
from pathlib import Path
# import matplotlib.pyplot as plt


class World:
    '''
    Class representing the World in which the simulation takes place.
    '''

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.tiles = []
        for i in range(width):
            self.tiles.append([])
            for _ in range(height):
                self.tiles[i].append([])
        self.objects = {}  # object id with coordinates
        self.population = []  # list of people created

    def create_person(self, x: int, y: int, name, parent=None):
        '''
        Initializes and places a new Person in World.

        Parameters:
        x: x-coordinate of the Person
        y: y-coordinate of the Person
        parent: parent of the Person
        '''
        try:
            assert x < self.width
            assert y < self.height
        except AssertionError:
            print(f'PERSON NOT CREATED: object out of bounds ({x},{y})')
            return None
        try:
            assert len(self.tiles[x][y]) == 0
        except AssertionError:
            print(f'PERSON NOT CREATED: object {self.tiles[x][y]} found at '
                  f'({x},{y})')
            return None

        from scripts.anthrop import Person
        person = Person(name, parent)
        # place person
        self.tiles[x][y] = [person]
        self.objects[id(person)] = (x, y)
        self.population.append(person)
        return person

    def create_inanimate(self, x: int, y: int, name):
        '''
        Initializes and places a new Inanimate object in World.

        Parameters:
        x: x-coordinate of the Inanimate object
        y: y-coordinate of the Inanimate object
        '''
        try:
            assert x < self.width
            assert y < self.height
        except AssertionError:
            print(f'OBJECT NOT CREATED: object out of bounds ({x},{y})')
            return None
        try:
            assert len(self.tiles[x][y]) == 0
        except AssertionError:
            print(f'OBJECT NOT CREATED: object {self.tiles[x][y]} found at '
                  f'({x},{y})')
            return None

        inanimate = Inanimate(name)
        # place object
        self.tiles[x][y] = [inanimate]
        self.objects[id(inanimate)] = (x, y)
        return inanimate

    def attribute_sound(self, source_obj, sound) -> None:
        '''
        Place Sound on its source object in World.

        Parameters:
        source_obj: object from which the Sound is produced
        '''
        if not self.object_exists(source_obj):
            return None

        x, y = self.get_coords(source_obj)
        self.tiles[x][y].append(sound)
        self.objects[id(sound)] = (x, y)

    def object_exists(self, obj) -> bool:
        '''
        Returns True if object exists in the world, False otherwise.

        Parameters:
        obj: object to check for existence
        '''
        try:
            assert id(obj) in self.objects
        except AssertionError:
            print(f'OBJECT NOT FOUND: {obj}')
            return False
        return True

    def get_dist_between(self, obj1, obj2) -> float:
        '''
        Gets distance between two provided objects,
        first checking they exist in the world.
        '''
        for obj in [obj1, obj2]:
            if not self.object_exists(obj):
                return None

        x1, y1 = self.get_coords(obj1)
        x2, y2 = self.get_coords(obj2)
        return np.linalg.norm([x1 - x2, y1 - y2])

    def get_nearby_from_object(self, obj, radius: float) -> list:
        '''
        Returns list of nearby objects within a radius relative
        to a provided object.

        Parameters:
        obj: object from which to calculate distance
        radius: distance within which to find nearby objects
        '''
        if not self.object_exists(obj):
            return None

        coords = self.get_coords(obj)
        return self.get_nearby(coords[0], coords[1], radius)

    def get_coords(self, obj) -> tuple:
        '''
        Returns (x,y) coordinate tuple of provided object if found in map.

        Parameters:
        obj: object to find in the map
        '''
        return self.objects.get(id(obj), None)

    def get_nearby(self, x: int, y: int, radius: float) -> list:
        '''
        Returns list of nearby objects within a radius relative
        to provided coordinates.

        Parameters:
        x: x-coordinate from which to calculate distance
        y: y-coordinate from which to calculate distance
        radius: distance within which to find nearby objects
        '''
        nearby = []
        for i in range(len(self.tiles)):
            for j in range(len(self.tiles[i])):
                objs = self.tiles[i][j]
                if objs == []:
                    # no objects at this location
                    continue
                dist = np.linalg.norm([x - i, y - j])
                for obj in objs:
                    if type(obj) is Sound:
                        # inverse relative volume
                        nearby.append([obj, dist/obj.volume])
                    elif dist <= radius:
                        nearby.append([obj, dist])
        return nearby

    def show(self) -> None:
        for y in range(len(self.tiles[0])):
            row = ''
            for x in range(len(self.tiles)):
                t = self.tiles[x][y]
                if t:
                    row += 'x '
                else:
                    row += '• '
            print(row)


class Sound:
    def __init__(self, save_path: Path, volume: float, sample_rate: int) -> None:
        '''
        Parameters:
        filename: wave file path
        properties: settings
        '''
        self.path = save_path
        self.name = save_path.stem
        self.volume = volume
        self.sample_rate = sample_rate
        self.read()

    def read(self):
        with open(self.path, 'r') as f:
            wave = sf.read(f, samplerate=self.sample_rate, format="RAW", subtype="PCM_S8", channels=2)
        # breakpoint()

    def __str__(self):
        return 's:' + self.name[:8]

    def __repr__(self):
        return str(self)

    def compare(sound1: 'Sound', sound2: 'Sound') -> None:
        '''
        TODO:
        This looks like an ideal application
        for the cross correlation function,
        which will show the correlation between the two waveforms
        for every time offset between the two.
        This is done by first removing the mean from each waveform,
        and then multiplying the two resulting zero-mean waveforms
        together element by element and summing the result,
        repeating for each possible sample shift between the waveforms.
        These results can be scaled by the product
        of the standard deviation of the two waveforms,
        which would normalize the result similar to what is done
        in the Pearson correlation coefficient.
        '''
        pass


class Inanimate:
    def __init__(self, name: str):
        self.name = name
