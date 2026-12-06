
#include <TargetConditionals.h>
#if TARGET_OS_IOS == 1
  #import <UIKit/UIKit.h>
#else
  #import <Cocoa/Cocoa.h>
#endif

#define IPLUG_AUVIEWCONTROLLER IPlugAUViewController_vNAMGeneric
#define IPLUG_AUAUDIOUNIT IPlugAUAudioUnit_vNAMGeneric
#import <NAMGenericAU/IPlugAUAudioUnit.h>
#import <NAMGenericAU/IPlugAUViewController.h>

//! Project version number for NAMGenericAU.
FOUNDATION_EXPORT double NAMGenericAUVersionNumber;

//! Project version string for NAMGenericAU.
FOUNDATION_EXPORT const unsigned char NAMGenericAUVersionString[];

@class IPlugAUViewController_vNAMGeneric;
