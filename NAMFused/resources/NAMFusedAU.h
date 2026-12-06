
#include <TargetConditionals.h>
#if TARGET_OS_IOS == 1
  #import <UIKit/UIKit.h>
#else
  #import <Cocoa/Cocoa.h>
#endif

#define IPLUG_AUVIEWCONTROLLER IPlugAUViewController_vNAMFused
#define IPLUG_AUAUDIOUNIT IPlugAUAudioUnit_vNAMFused
#import <NAMFusedAU/IPlugAUAudioUnit.h>
#import <NAMFusedAU/IPlugAUViewController.h>

//! Project version number for NAMFusedAU.
FOUNDATION_EXPORT double NAMFusedAUVersionNumber;

//! Project version string for NAMFusedAU.
FOUNDATION_EXPORT const unsigned char NAMFusedAUVersionString[];

@class IPlugAUViewController_vNAMFused;
