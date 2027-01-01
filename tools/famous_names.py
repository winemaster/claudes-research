"""Names for tools/famous_overnight.py (session 80): people who are well known, and people made up for the purpose.

FAMOUS: name, year of birth, countries accepted as the country of birth (then or now). Years checked against Wikidata
on 2027-01-01. MADE_UP: a first and a last name put together, from the same languages, with no person of that exact
name in Wikidata on the same day (people who aren't in Wikidata can of course bear them).
"""
FAMOUS = [l.split("|") for l in """Roger Bannister|1929|England,United Kingdom,UK,Britain
Minnie Pearl|1912|United States,USA,US,America
Christopher Wren|1632|England,United Kingdom,UK,Britain
Emmy Noether|1882|Germany
Niels Bohr|1885|Denmark
Edvard Grieg|1843|Norway
Amelia Earhart|1897|United States,USA,US,America
Buster Keaton|1895|United States,USA,US,America
Rosalind Franklin|1920|England,United Kingdom,UK,Britain
Gregor Mendel|1822|Austria,Czech,Silesia
Jesse Owens|1913|United States,USA,US,America
Clara Schumann|1819|Germany
Roald Amundsen|1872|Norway
Ernest Shackleton|1874|Ireland
Maria Montessori|1870|Italy
Georges Seurat|1859|France
Hannah Arendt|1906|Germany
Johannes Kepler|1571|Germany
Antonio Vivaldi|1678|Italy,Venice
Enrico Fermi|1901|Italy
Simone de Beauvoir|1908|France
Louis Braille|1809|France
Dorothy Parker|1893|United States,USA,US,America
Louis Armstrong|1901|United States,USA,US,America
Florence Nightingale|1820|Italy
Alan Turing|1912|England,United Kingdom,UK,Britain
Rudolf Diesel|1858|France
Astrid Lindgren|1907|Sweden
Ingmar Bergman|1918|Sweden
Selma Lagerlöf|1858|Sweden
Jean Sibelius|1865|Finland
Karen Blixen|1885|Denmark
Edward Jenner|1749|England,United Kingdom,UK,Britain
Ada Lovelace|1815|England,United Kingdom,UK,Britain
Humphry Davy|1778|England,United Kingdom,UK,Britain
Michael Faraday|1791|England,United Kingdom,UK,Britain
Wilhelm Röntgen|1845|Germany,Prussia
Gustav Mahler|1860|Austria,Czech,Bohemia
Otto Hahn|1879|Germany
Paul Klee|1879|Switzerland
Carl Jung|1875|Switzerland
Jean Piaget|1896|Switzerland
Marcel Proust|1871|France
Edith Piaf|1915|France
Jacques Cousteau|1910|France
Maurice Ravel|1875|France
Federico Fellini|1920|Italy
Luigi Galvani|1737|Italy
Maria Callas|1923|United States,USA,US,America
Anton Chekhov|1860|Russia
Dmitri Mendeleev|1834|Russia
Yuri Gagarin|1934|Russia,Soviet,USSR
Babe Ruth|1895|United States,USA,US,America
Rosa Parks|1913|United States,USA,US,America
Rachel Carson|1907|United States,USA,US,America
Edwin Hubble|1889|United States,USA,US,America
Billie Holiday|1915|United States,USA,US,America
Emily Dickinson|1830|United States,USA,US,America
Patsy Cline|1932|United States,USA,US,America
Alexander Fleming|1881|Scotland,United Kingdom,UK,Britain""".split("\n")]
FAMOUS = [(n, int(y), c.split(",")) for n, y, c in FAMOUS]

MADE_UP = [n.strip() for n in """
Tobias Wendorf, Margaret Colby, Adrian Thorley, Ingrid Halvarsen, Lukas Brettner, Celia Marchbank, Henrik Dalgren, Walter Gressing, Beatrice Lomond, Anselm Kirchhof, Nora Fenwick, Elise Vaillancourt, Giulio Ferranti, Carla Bentivenga,
Oskar Lindqvist, Maud Ashdown, Reginald Stokeley, Hedda Norrby, Piet Vandermeer, Lotte Siebrand, Emil Hartwick, Dorothea Kranz, Hugh Pemberley, Sylvia Garrick, Irma Toivonen, Alistair Dunmore, Odile Marchetti,
Friedrich Aumann, Gertrud Seyfert, Laurence Whitcombe, Harriet Bellamy, Nikolai Starov, Ruben Oldenkamp, Greta Solheim,
Cedric Hawthorn, Muriel Tansley, Stefan Rautenberg, Paulina Dresch, Julian Farrow, Agnes Kittredge, Ettore Bassini, Livia Montefusco,
Solveig Brandvold, Edmund Trevelian, Winifred Halloran, Konrad Bechtel, Percival Lowther, Constance Ridley,
Armand Delcourt, Yvette Chaumont, Mikhail Gradov, Vera Sokolnik, Theodore Haskins, Eleanor Brightwell, Jasper Coldham, Prudence Averill,
Matthias Rohrbach, Helga Steinmark, Fabio Lucarelli, Renata Colombari, Karin Fosselius, Clarence Whitlow, Estelle Romney,
Gerald Ashcombe, Ivy Thornbury, Magda Kowalik, Colette Bourdin, Simon Hargrave, Phyllis Denholm,
Viktor Lanskoy, Ludmila Orlenko, Arvid Sundstrom, Britta Hjelmqvist, Norman Cresswell, Adelaide Foxley, Ernst Wolfart, Klara Mitterer,
Silvio Ravagnan, Bianca Torriani, Desmond Oakley, Louisa Pennington, Jurgen Hallstein, Annelise Vogt, Basil Merriweather, Cora Winstead,
Etienne Jolivard, Mathilde Rousset, Sergei Malyshkin, Nadia Petrenko, Archibald Lorne, Edna Mayfield, Knut Aasheim, Liv Torgersen,
Gordon Blakemore, Hester Langford, Elfriede Pohl, Dario Santarelli, Flavia Morandini, Quentin Harwood, Josephine Tilbury,
Pascal Verdier, Simone Lachapelle, Galina Mirova, Leonard Stanwick, Millicent Hobart, Torsten Alder, Frida Lindholt,
Wallace Kingsbury, Rowena Carlisle, Hubert Ganz, Trudi Ackerlund, Corrado Bellini, Pia Salvestrin, Opal Henshaw,
Agathe Fontenel, Pavel Rudin, Zoya Karpinska, Lavinia Thrupp, Sven Oberg, Dagmar Ulvestad
""".replace("\n", " ").split(",")]
