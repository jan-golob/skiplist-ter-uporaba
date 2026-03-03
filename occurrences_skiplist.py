from random import random as rd
#from itertools import groupby
from itertools import chain
from collections import Counter
import numpy as np

#________SKIP~LIST____________
class Node:  
    def __init__(self, height = 1, index = None, l=0, i=0, n=1):
        self.index = index
        self.h = height
        self.next = [None]*height
        if l > 0:
            self.occurances = [0 for _ in range(l)]
            self.occurances[i] += n
        else:
            self.occurances = None

class SkipList:
    def __init__(self, number_of_tables, starting_list=None, p=0.5):
        self.head = Node()
        self.maxHeight = 1
        assert p< 0.6
        "for p=0.5 the expected height for 3 000 000 data entries is 22"
        self.p = p
        self.l = number_of_tables
        # We use this table for nan's because they return false for any comparison
        self.nan_table = [0 for _ in range(self.l)]
        self.nan_bool=False
        if starting_list is not None:
            self._from_list(starting_list)
#            self.graph()
    
    def _contains(self, index, previous):
        item = previous[0].next[0]
        if item is not None and item.index == index:
            return (True,item)
        return (False,None)
    
    def _find(self, index):
        previus_nodes = [None]*self.maxHeight
        x = self.head
        for j in reversed(range(self.maxHeight)):
            while x.next[j] is not None and x.next[j].index < index:
                x = x.next[j]
            previus_nodes[j] = x
        return previus_nodes

    def contains(self, index):
        if index != index:
            return self.nan_bool
        previous = self._find(index)
        return self._contains(index, previous)[0]
    
    def get(self, index):
        if index != index:
            return(np.nan,self.nan_table)
        previous = self._find(index)
        (cont_bool,item) = self._contains(index,previous)
        if cont_bool:
            return (item.index, item.occurances)
        else:
            return(index, [0 for _ in range(self.l)])
    
    def update(self, index, i):
        if index != index:
            self.nan_table[i] += 1
            self.nan_bool=True
            return
        # updates the (skip)list of ocurances,
        # index apears in i-th table
        previus_nodes = self._find(index)
        (cont_bool,item) = self._contains(index, previus_nodes)
        if cont_bool:
            # if index already exists, update its occurrence table
            item.occurances[i] += 1
        else:
#            h = self.randomHeight()
            h = randomHeight(self.p)
            _node = Node(h, index, self.l, i)
            #check if we increased the max height
            if h > self.maxHeight:
               #squeeze the new node between the existing ones
                for j in range(self.maxHeight):
                    tmp_node= previus_nodes[j]
                    _node.next[j] = tmp_node.next[j]
                    previus_nodes[j].next[j] = _node
               #increase the size of head and add the pointer to the new entry
                for _ in range(h-self.maxHeight):
                    self.head.next.append(_node)
                # update the max height
                self.maxHeight = h
            else:
                for j in range(h):
                    tmp_node= previus_nodes[j]
                    _node.next[j] = tmp_node.next[j]
                    previus_nodes[j].next[j] = _node

    def __iter__(self):
        # iterate by nodes
        self.iter_node = self.head
        return self
    
    def __next__(self):
        if self.iter_node is not None:
            tmp_node= self.iter_node
            self.iter_node = self.iter_node.next[0]
            return tmp_node
        else:
            raise StopIteration
            
    def occurances(self):
        # iterate by indexes and their respective apearances in the tables
        generator = ((node.index, node.occurances) for node in self)
        next(generator)
        if self.nan_bool:
            _nan_node = [(np.nan,self.nan_table)]
            return chain(_nan_node, generator)
        return generator
    
    def _from_list(self, x_s):
        # Iniciates the skiplist, 
        assert self.head.next[0] is None, "Only use this method in the begining"
#        print("sorting list")
        y_s = []
        for x in x_s:
            if x != x:
                self.nan_table[0] += 1
                self.nan_bool=True
            else:
                y_s.append(x)
        y_s.sort()
#        print("done")
        period = round(1/self.p)
        last_nodes = [self.head]
        i=0
        for x,n in Counter( y_s).items():
            i+=1
            h = balancedHeight(i,period)
#            h = self.balancedHeight(i,period)
            _node = Node(h,x,self.l,0,n)
            if h > self.maxHeight:
                for j in range(self.maxHeight):
                    last_nodes[j].next[j] = _node
                    last_nodes[j] = _node
                for _ in range(h-self.maxHeight):
                    self.head.next.append(_node)
                    last_nodes.append(_node)
                self.maxHeight = h
            else:
                for j in range(h):
                    last_nodes[j].next[j] = _node
                    last_nodes[j] = _node
        
    def graph(self):
        # print a graph of how the skiplist looks
        generator = ((node.index, node.h) for node in self)
        if self.nan_bool:
            print("|NaN|")
        print ("|" + "head|"*self.maxHeight)
        next(generator)
        for (ind,hgt) in generator:
            print("|" + "{0}|".format(ind)*hgt)
            
    def to_csv(self, file_name, header=None, separator=";"):
        if header is None:
            header=["ID"]+["collumn {}".format(nmb) for nmb in range(self.l)]
        string = separator.join(header)
        assert string.count(separator)==self.l,"the header is too long or it contains the separator"
        with open(file_name,"w") as file:
            file.write(string)
            for (entry, occ_table) in self.occurances():
                file.write('\n')
                file.write(str(entry))
                for n in occ_table:
                    file.write('{0}{1}'.format(separator,n))
            
#    def randomHeight(self):
#        height = 1
#        while rd()<self.p:
#            height += 1
#        return height                
#    
#    def balancedHeight(self, j, period):
#        h=0
#        rem = 0
#        while rem == 0:
#            h+=1
#            rem = j%period
#            j = j//period
#        return h
#----------------------------------------------
 
def randomHeight(p):
    height = 1
    while rd()<p:
        height += 1
    return height
       
def balancedHeight(j, period):
    h=0
    rem = 0
    while rem == 0 and j!=0:
        h+=1
        rem = j%period
        j = j//period
    return h           

#-----------TESTING
#
#test = SkipList(number_of_tables=2, starting_list=[15,13, 23, 3, 5, 100,5, 523])
#test.graph()
#test.update(2,0)
#test.update(np.nan,1)
#test.update(2,1)
#test.update(13,0)
#test.update(1,0)
#test.update(5,1)
#test.update(5,0)
##test.to_csv("test.csv")
#print("---")
#test.graph()
#
#string_test = SkipList(number_of_tables=4, starting_list=["Janez", "Matej", "Miran", "Marjan", "Violeta"])
#string_test.update("Nigel",1)
#string_test.update("Janez",1)
#string_test.update("",1)
#string_test.graph()